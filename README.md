dm me if u find any issues i'll respond when i can

## rosemary (use this one)

runs the mac client through [Rosemary](https://github.com/microlift/rosemary) instead of mocktail. same version as the server (0.712) and no mocktail. thank god

u need everything in requirements below EXCEPT mocktail, + `git`, `cargo`, and `unzip` cause it builds rosemary from source

1. do steps 1, 3, 5, and 6 of the setup below. skip 2 and 4, those are mocktail's
2. run this once. it makes the proxy's certificate, downloads the mac client straight from roblox, then patches and builds rosemary. takes a few minutes:
   ```
   ./setup-rosemary.sh
   ```
3. play:
   ```
   ./launch-rosemary.sh
   ```
4. when ur done:
   ```
   ./stop-rosemary.sh
   ```
   closing the window is NOT enough, apache stays up and listens on ur whole network

everything it makes goes in `rosemary/`. log is `rosemary/client.log`. if it breaks, delete `rosemary/` and run setup again

- `patches/rosemary.patch` adds a metal texture copy rosemary doesn't have. without it the client dies after 2 seconds
- DON'T force opengl to get around that, all ur meshes go grey
- error 260 means the client didn't get the server's settings. use the launch script, don't start the client yourself

## requirements

- x86_64 linux with a vulkan gpu
- [Mocktail](https://github.com/komaruworld/mocktail) 1.0.5 as `~/Downloads/Mocktail-1.0.5-x86_64.AppImage`
- `umu-run` and GE-Proton 11.5. THEY ARE TO BE EXPECTED AT `~/.local/share/madwine/umu/umu/umu-run` and `~/.local/share/madwine/proton/GE-Proton11-5-x86_64`. Change their paths if they're elsewhere.
- `python3` with `cryptography`, `node`, `openssl`, `curl`, and `ss`
- `Bnuy-Plaza-Client.zip` from this repo's releases

## setup (mocktail)

1. clone the repo and extract `Bnuy-Plaza-Client.zip` into it, so `Bnuy Plaza Client/` sits next to `launch-render-check.sh`.
2. start mocktail (i know mocktail's ass I hate it too) once on its own so it downloads its engine. This setup is built for payload 3222 (engine 2.742.0.1059), which lands in `~/.local/share/mocktail/payloads/3222-a67a91ef96c700c0730acd36a250c2f93cfafbc1/`. leave `updates.automatic: true` in `~/.config/mocktail/config.yaml`.
3. Point the hosts at your machine and let let normal users open ports 80 and 443:
   ```
   sudo ./root-setup.sh
   ```
4. make the proxy's certificate authority and the CA bundle Mocktail trusts:
   ```
   ./make-ca.sh
   ```
   this writes `mocktail/proxy/ca.key`, `mocktail/proxy/ca.crt`, and `mocktail/cacert_bnuy.pem`. DO NOT SHARE `ca.key` (idk why ud do that).
5. fill in ur account, the client ships with every credential blank:
   - `Bnuy Plaza Client/webserver/accountdetails.txt` needs your bnuy `displayname`, `username`, `userid`, `authticket`, and `characterappearanceid`. if u have the client on a sloperating system (win), copy the file from there.
   - `Bnuy Plaza Client/webserver/apache/www/DO_NOT_SHARE/DONTSHAREIDIOT.txt` and `DONTSHAREIDIOT2.txt` each take one `.ROBLOSECURITY` cookie on one line, apache uses it to download assets from Roblox. **PLEASE** use an alt account. apache refuses to serve this folder.
   - the files under `www/oauth/` and `www/studio-login/v1/login.php` contain `YOUR_ROBLOSECURITY_HERE`. replace it with the same cookie (i didn't need to say this).
6. allow asset downloads from Roblox. the launch script won't start without this. The first join fetches about 2550 assets with that cookie:
   ```
   touch "Bnuy Plaza Client/webserver/apache/www/bnuylocal/.allow_remote"
   ```

## run (mocktail)

```
./launch-render-check.sh
./stop-render-check.sh
```

the launch script starts appache, UDPProxy, the proxy, and then mocktail straight into the place. it backs up `config.yaml` and turns on its `network` block (`proxy_scheme`, `proxy_host`, `proxy_port`, and `ca_bundle`). those keys HAVE to be there, commented out, as mocktail writes them by default. stop script kills everything and restores `config.yaml`.

Options for the launch script:

| var | effect |
|---|---|
| `BNUY_DEBUG=1` | verbose mocktail logs in `mocktail/debug/`, + vulkan validation if `vulkan-validation-layers` is installed |
| `RDC=1` | renderdoc capture layer. press f12 in game, captures go to `mocktail/rdc/` |
| `BNUY_V7=1` | turns on the engine's v7 mesh flags. the proxy still converts v7 meshes to v4 |

## others

- `mocktail/apk2payload.py` builds a mocktail payload from another roblox android apk (`.apk` or `.apkm`). uses the payload 3222 manifest as its template. `python3 -I mocktail/apk2payload.py <apk> <version name> <version code>`, and `--revert` goes back to 3222
- `pin/` is a `pcre.dll` forwarder that fixes an 18 second apache stall under wine. client zip already has it built in. to rebuild rebuild it, rename the stock `pcre.dll` to `pcre_real.dll` and run `i686-w64-mingw32-gcc -shared -s -o pcre.dll p.c p.def`
- `patches/` holds every change made to the stock client's php and `httpd.conf`. THEY'RE ALREADY APPLIED in the zip,  these are kept so you can see what differs from stock
- `bnuy` launches the client under proton. that route does not work, cause of byfron being a bitch, however, it stays for reference.
