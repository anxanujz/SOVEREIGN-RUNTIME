# SOVEREIGN Antigravity ACP integration

This adds actual ACP client and same-device companion code, not a replacement
Linux runtime, signed APK, or stock Galaxy S23 compatibility claim.

## App integration

Keep `com.anxanuj.sovereign`, your current target SDK, JNI libraries and runtime
manifest. Do not wire this feature to the unfinished native rootfs screen.
Copy the four Kotlin files from `android/` to the existing
`com.anxanuj.sovereign.runtime.acp` package. Declare
`android.permission.INTERNET` only if missing; the transport is TCP over the
numeric address `127.0.0.1` and never listens or connects remotely on Android.
No media, accessibility, Termux RUN_COMMAND, VPN, or elevated permissions
are needed by this prototype. Use a feature toggle distinct from the native
runtime installation state; leave off in release builds before a phone pass.

1. In a user-opened Antigravity setup screen, allow the user to choose
   **Connect to Termux on this phone**. It is a separate app. Do not imply the
   existing SOVEREIGN installer prepared a local rootfs.
2. On an I/O worker, call
   `TermuxAcpSession.connect(port, pairingCode, workspace, appVersion, onEvent)`.
   Use the exact workspace shown by the companion. Keep pairing input temporary,
   never log it, never persist it, and clear the UI fields after pairing.
   Invoke rendering on the UI thread; do not call blocking work there.
3. Call `openProject()`. If `Ready`, show the chat. If
   `GoogleSignInRequired`, expose a **Sign in with Google** button. Only an
   explicit user tap may call `signInWithGoogle()`; the client requests
   Google's advertised `oauth-personal` ACP method and checks for a session
   again. Use the vendor's actual browser flow, not an embedded login form,
   pasted tokens, a Gemini key, an Android Credential Manager substitution, or
   SOVEREIGN callback URI impersonation. Actual S23 browser launch/callback
   behavior is still a device acceptance item. If the companion cannot open
   its browser from the noninteractive process, the supported fallback is
   user-run `agy acp --login` in Termux, then start a fresh relay and pair again.
4. Use `prompt(text)` to send a user-written message. Render streamed
   `AcpEvent.Text` and tool metadata as data only. For every
   `AcpEvent.Permission`, display the operation and **one-tap allow once or
   deny**; call `resolvePermission` with the returned token and selected option
   (null to cancel). Never auto-grant. The client does not expose Android file
   or terminal methods to the agent. It is not a sandbox for code already
   running under the Termux UID; never point the companion at a sensitive Termux
   account or workspace you do not intend to share with the agent.
5. Support Cancel and disconnect. Close the session/socket when the user ends
   the connection or switches workspace. The relay accepts one pairing and
   exits after disconnect; no background listener or account credential handoff.

If the package `anx.sovere` is evaluated separately, its ten-byte length is
relevant only to AntiGem's old prefix mapping. It is a separate Android app
identity and does not make app-home executable code permitted. This ACP route
needs neither that change nor a termux-prefix rewrite.

## Optional same-phone companion setup

In separately installed [official Termux](https://github.com/termux/termux-app),
bootstrap Python from Termux's normal authenticated repository (`pkg install python`).
Copy this source-only kit into Termux via Android's standard file-sharing
mechanisms that you explicitly grant. Choose packages with the profile script:

```sh
python3 profiles/termux_profiles.py full
python3 profiles/termux_profiles.py full --apply
# Or minimal, or:
python3 profiles/termux_profiles.py custom --groups javascript python-pip --apply
```

The previews and three signed-index transactions were verified on Linux.
Applying uses the user's normally authenticated Termux sources interactively;
it does not promise installation with old Termux builds, altered mirrors or
conflicting packages. There are no mirrored .debs or hidden third-party sources.
No packages are installed in SOVEREIGN.

Use [Google's official CLI install instructions](https://antigravity.google/docs/getting-started/?tab=cli)
from the Termux UI, not from SOVEREIGN. [Google's installer](https://antigravity.google/cli/install.sh)
selects its Android/Bionic build in Termux; use the default path. If needed,
check `agy --version` before pairing. SOVEREIGN does not fetch, modify or
redistribute the proprietary executable.

```sh
mkdir -p ~/projects/sovereign-acp-test
python3 companion/sovereign_acp_relay.py --workspace ~/projects/sovereign-acp-test
```

The relay prints the port, one-time pairing code, and absolute workspace path.
Use them in SOVEREIGN within three minutes. The pairing code protects local
IPC from opportunistic apps; it is not a Google token or API key. Do not log
or share it. This does not protect against an OS compromise or a Termux process
running under the same UID. The relay only binds localhost and only starts
the unmodified fixed CLI after pairing. It does not use Termux RUN_COMMAND or
an exported Android service.

## Verified and outstanding

- Linux host: Kotlin client → authenticated loopback relay → actual official
  unmodified Google `agy acp` v1.5.28 (sandboxed offline, fresh home). It
  negotiated protocol v1, offered personal Google auth, and refused
  `session/new` before sign-in. No authentication, prompt or account access
  was sent to Google during testing.
- Mock test covers the separate Google action, authenticated-session fixture,
  streamed prompts, explicit permission and cancellation. This does not verify
  post-login behavior against the vendor.
- The official Google Android ARM64 archive was verified against its SHA-512
  manifest and the ELF identified as Bionic with `/system/bin/linker64`.
  Android API 34 compilation passed. Neither the CLI nor this integration was
  run on a physical S23 by the release author.
- S23 acceptance: add the Kotlin sources to the actual app; build/sign with
  unchanged ID and SDK; install official Termux and upstream AGY; pair once
  on the phone; test first Google sign-in, browser return, in-app text
  streaming, then a clearly allowed edit to a disposable project, deny a
  second tool operation, cancel a turn, disconnect and reconnect. Record the
  exact error if CLI launch, OAuth, browser or session fails. Do not include
  raw auth URL/token/log payloads or account email in shared logs.

Standalone in-app equivalents of the complete package-managed AntiGem distro
are blocked for the unchanged requirements. Modern Android supports signed
APK-bundled native libraries; a GitHub rootfs download into writable app
storage is not a supported native executable delivery path. We did not
port AntiGem's proprietary-binary modification or private hub protocol.
The separate Termux profiles provide a practical candidate without changing
SOVEREIGN's code-execution boundary, but do not constitute a SOVEREIGN rootfs
or self-installing Full/Minimal/Custom release.

References: [Google ACP](https://antigravity.google/docs/cli/acp/),
[Google supported integration terms](https://antigravity.google/terms/),
[ACP v1](https://agentclientprotocol.com/protocol/v1/overview),
[Android app-home execution restrictions](https://developer.android.com/about/versions/10/behavior-changes-10#execute-permission),
[prior compatibility findings](https://github.com/anxanujz/SOVEREIGN-RUNTIME/blob/main/STRICT_ANTIGEM_COMPATIBILITY.md).
