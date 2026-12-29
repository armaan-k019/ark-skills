---
name: offline-tests
description: Prove a test suite never touches a real service, by running it with the network blocked, then fix the tests that needed it. Use before running an unfamiliar suite that has API clients, keys, or a database in it, when a test is slow or flaky for no clear reason, after a test hit a live API, or when asked "do the tests hit the network?", "mock the API in tests", or "why does this fail offline?".
---

# Offline Tests

A test that calls a live API can spend money, change real data, get an address rate limited, and fail when nothing is broken. It also passes quietly, so nobody notices.

Written from 2026-12-28, when a test run called live public market APIs by accident. A second suite had a network block that allowed localhost, so a proxy on 127.0.0.1 could still carry real requests out. Not adapted from a third party.

`check-audit` asks whether a check can fail. This asks whether it reaches outside.

## Step 1: Look before the first run

Search the tests and what they import for HTTP clients, SDKs, hosts, and database URLs, and see which `.env` files get loaded. Name any real service you find. Do not run the suite with the network on "just to see".

## Step 2: Run it blocked

```sh
<ark-skills>/offline-tests/scripts/offline.sh <the project's test command>
```

macOS only. Every process the command starts loses the network and name lookups. Loopback still works, so tests can start their own servers, and proxy settings are removed. It checks that the block holds before it runs anything, and exits 2 if not. Install packages first, since installs need the network.

On Linux: `docker run --network none`, or a network namespace.

**What still gets out:** anything a process outside the block does for the test. Docker containers, a local database that is a tunnel to a real one, and a local server that calls an API are all reached through loopback. Stop them, or add `--no-local`.

## Step 3: Read the result

- **Fails blocked:** the test needs the network. List it with the service it wanted.
- **Passes blocked:** safe to run this way, but it may still try. Code that catches the error and falls back passes both ways, and then calls the real service on the next normal run. Step 4's guard finds those.
- **Same failures before and after:** compare with a normal run only after Step 1 showed that a normal run is harmless.

## Step 4: Put the guard in the suite

The script protects this run. A guard in the test setup protects every later one:

- Replace the connect call in the one shared setup file (`conftest.py`, Vitest's `setupFiles`) with one that raises and names the host. In Python that is `socket.socket.connect`, `connect_ex`, and `socket.getaddrinfo`.
- Record each attempt and fail the test at teardown if there was one, so a swallowed error still turns it red.
- Allow loopback only if a test needs it. If you do, also clear the proxy variables and set `NO_PROXY=*`.
- Test the guard: one test that tries a documentation address (`192.0.2.1`) and expects the guard's own error. Remove the guard once and watch that test fail.
- A subprocess does not inherit the guard. Those tests need the script, or their own fake.

## Step 5: Fix the tests that needed it

Fake the outermost edge (the HTTP call), not the function under test. Use a small saved response with keys and personal data removed, and include one error response. Keep the assertions as they were. Never skip a test to get it passing offline.

A test whose purpose is to check the live service is a different thing: move it behind an explicit command or marker that the default run leaves out, and say what it calls and costs.

## If one already got out

Say so right away: which service, roughly how many calls, whether any of them wrote or cost something. Then block it before the next run.

## Report

```
Offline: <n> passed, <n> failed with the network blocked (<command>)
Reached out: <test>: <service>, now <faked | moved to a live command>
Guard: <file>, tested by <test>
Not covered: <subprocesses, containers, live checks>
```

## Tested

`python3 offline-tests/scripts/test_offline.py` on macOS 26: TCP, UDP, IPv6, child processes, and a local proxy are blocked; loopback and exit codes pass through. The script does not list what was attempted: macOS's log left out Node's blocked calls, and a list with gaps would read as a clean result.
