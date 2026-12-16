# NotASnake                                    
## Yes, this is just Snake. The good, niche type.
To do so, write to [this email](silverballermicro47@hotmail.com) with your ideas!  
[Official Website](https://notasnake.tilda.ws) (recently updated) or [this one](notasnake.tb.ru)   
[Closed Beta Test Registration](https://notasnake.tilda.ws/closedbeta)  
Now also available at [Itch.io](skulldozeeer.itch.io/notasnake)

Game by Danil Panchuk, Russia

How to NotASnake - Source code thing

Requirements: Python 3.12 (or 3.11), `pygame-ce`, and `cx_Freeze` for compiling.

Play from source
```text
python -m pip install pygame-ce
python NotASnake.v3.6.py
```
On Linux, use a venv and add `NAS_WINDOWED=1` if you do not want the
fullscreen-by-default behaviour.
Compile with cx_Freeze
```text
python -m pip install pygame-ce cx_Freeze
python setup.py build
```

# Privacy & No-Tracking

**NotASnake does not use telemetry, analytics, advertising, or remote tracking.**

There is no NotASnake server. The game does **not** send gameplay data, statistics, achievements, crash reports, or system information to the developer or to any third-party service, and it does not phone home.

Single-player and Classic Local Multiplayer do not use the network at all.

## LocaLAN multiplayer (3.6)

LocaLAN is the one exception to "no network traffic", and it only runs when you deliberately host or join a LocaLAN game. It connects two copies of the game directly to each other on the same local network. Nothing is sent to the developer, and no Internet connection or port forwarding is required.

### What is shared, and with whom

While hosting or joining, the other player's computer — and, technically, other devices able to observe traffic on the same local network — can see:

- Your **local IP address** (the address your router gave your computer, e.g. `192.168.x.x`). This is how the two games find each other.
- The **6-digit room code**. When joining by code, your computer broadcasts the code to the whole local network to find the host, and the host replies to confirm the match. The code is also sent again when the direct connection is made.
- **Gameplay data only**: snake positions and directions, food and leftover positions, scores, the game phase/countdown/winner, and a fewhost settings that affect the match (difficulty, double food, hardcore, wrap-around). The joining player sends only their direction inputs.

LocaLAN does **not** send your save file, high scores, statistics,achievements, settings beyond the match settings above, username, computer name, hardware information, or any files.



### What NotASnake stores locally

NotASnake keeps some information **on your own computer** so that its features work. This includes gameplay statistics, high scores, achievements, selected settings, tutorial status, and other game progress.

These files are stored locally in the game's `nasassets` directory.
They are never automatically uploaded anywhere by NotASnake.

NotASnake also creates local debug logs for troubleshooting. These can contain timestamps, game/debug events, crash information, file paths — which may include your Windows username — and Python tracebacks. These logs remain on your computer and are not automatically sent to anyone, so only share a debug log if you are comfortable with what is in it.

### External links

A few menu items can open your default web browser to an external page, after asking you first. Once your browser opens a website, that website's own privacy policy applies, just like any other browsing. NotASnake itself sends the website nothing.

**Your save file is yours. Your statistics are yours. NotASnake does
not phone home.**

Oh, and very important note! With Physical Edition v1 out... most of the game versions are broken! That is because I had no choice but to use my old laptop, having to re-import all python pips. And the setup.py I used for 90% of the versions i forgot to include 'import pygame'. oops! V2 will be out soon.

### Credits
PIXXEL - https://github.com/P1XXX4L , Game Icon Art, Music maker, and a Beta tester
##  PSA on Versions:
Order of updates:
v1.0 - v1.1 - v1.2 - v1.2.1 - v1.3 (TheBigOne) - v2.0 - v2.1/2.2 - v2.3 - v2.4 - v2.5 - v2.6 - v3.0 - v3.1 - 3.2 - 3.3 - 3.3.1 - 3.4 - 3.5 - 3.5.1 - PhysicalV1 - 3.5.2-pr1 - 3.5.2 - 3.6

Versions 1.2.1 and under were only py files, loaded by having to launch them directly with lots of struggles. if somebody wants to compile them into .exe for availability, go for it, but dont expect me to do it (MAKE A PULL)    

Important note: you should not unpack the .rar of the game in Program Files/Windows circa v3.0, due to NotASnake's .exe file trying to write debug logs to Windows-important directories, where it cannot write due to not having the right permissions. So the game shits itself and crashes. Desktop and any other directories should work absolutely ok.

IF you compile an old version and make a pull request, please write me or something...

## License
This project is licensed under the **GNU General Public License v3.0**.
See the [LICENSE](LICENSE) file for the full text.  
The music created for the game is made independently and is not allowed for distribution/selling under any circumstances and is affected by the GNU General Public License v3.0
