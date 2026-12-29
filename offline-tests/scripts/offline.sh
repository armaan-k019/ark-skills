#!/bin/bash
# Run a command with the network off, so a test suite cannot reach a real service.
# Loopback (127.0.0.1, ::1) and Unix sockets still work; name lookups do not.
# Usage: offline.sh [--no-local] <command> [args...]
#   --no-local   block loopback too
# The exit code is the command's own. Exit 2: the block could not be set up, and
# the command was not run. macOS only (it uses sandbox-exec).
set -uo pipefail

local_ok=1
if [ "${1:-}" = "--no-local" ]; then local_ok=0; shift; fi
if [ $# -eq 0 ]; then sed -n '2,8p' "$0" >&2; exit 2; fi

box=/usr/bin/sandbox-exec
if [ ! -x "$box" ]; then
  echo "offline.sh: no $box here, so nothing was run. On Linux use a network namespace or 'docker run --network none'." >&2
  exit 2
fi

# Later rules win. mDNSResponder is the socket macOS sends name lookups to, so it
# is closed again after the other Unix sockets are opened. "local ip" is only for
# bind and inbound: on outbound it also matches connections to anywhere.
profile='(version 1)(allow default)(deny network*)
(allow network* (local unix-socket))(allow network* (remote unix-socket))'
[ "$local_ok" = 1 ] && profile="$profile"'
(allow network-bind network-inbound (local ip "*:*"))
(allow network-outbound (remote ip "localhost:*"))'
profile="$profile"'
(deny network-outbound (literal "/private/var/run/mDNSResponder"))'

# A proxy on 127.0.0.1 would carry requests out past the block.
unset HTTP_PROXY HTTPS_PROXY ALL_PROXY http_proxy https_proxy all_proxy
export NO_PROXY='*' no_proxy='*'

# Prove the block works before trusting it: a plain connection to a public
# address must be refused by the sandbox (EPERM), not merely fail.
probe='use Socket; socket(my $s, PF_INET, SOCK_STREAM, 0) or exit 3;
exit 0 if !connect($s, sockaddr_in(443, inet_aton("1.1.1.1"))) && $!{EPERM}; exit 1'
if ! "$box" -p "$profile" /usr/bin/perl -e "$probe"; then
  echo "offline.sh: the block did not hold, so nothing was run." >&2
  exit 2
fi

exec "$box" -p "$profile" "$@"
