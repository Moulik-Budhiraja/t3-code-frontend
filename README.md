# T3 Code frontend for macOS

I use **⌘1–9** to switch between favorite models while I type. The numbers follow the order in the Favorites tab. The picker stays closed, and my draft and cursor stay where they are. An empty slot does nothing. These shortcuts replace T3 Code’s numbered thread jumps.

My **Codex two-line** theme puts the thread title on the first line and the project, badges and status or time below it. It hides the device, model and snooze button. Hover over a row to settle the thread.

<img src="sidebar-dark.png" width="48%" alt="Two-line sidebar in dark mode"> <img src="sidebar-light.png" width="48%" alt="Two-line sidebar in light mode">

The custom frontend also hides CPU and disk activity overload notices. Low memory and low disk space warnings still appear.

## Install

I tested this with T3 Code Beta **0.1.16** on macOS. The installer uses Python 3.9 or later and reads the frontend from your installed app. It checks the four JavaScript files it changes and stops if the build differs.

1. Download the [ZIP](https://github.com/Moulik-Budhiraja/t3-code-frontend/archive/refs/heads/main.zip), unzip it and open Terminal in the extracted folder.
2. Run `python3 install.py`. If the app is outside Applications, run `python3 install.py --app "/path/to/T3 Code (Beta).app"`.
3. In T3 Code, choose **View → Use Custom Frontend…**, paste the folder path printed by the installer and choose **Trust and Use**.
4. Select **Codex two-line** in **Settings → Appearance**. Leave **Boring sidebar (group by project)** off in **Settings → Labs**.
5. Star models in the picker, close it and press **⌘1** to select the first favorite.

For just the sidebar, run `python3 install.py --theme-only` and follow step 4. This skips the build check. Other versions may use a different sidebar layout.

## Updates and removal

The custom frontend stays on the build you installed. Before updating T3 Code, choose **View → Restore Bundled Frontend**. To rebuild, move the previous `~/.t3/frontends/codex-two-line` folder aside and run the installer again with a supported build.

To remove the theme, select another theme and delete `~/.t3/userdata/themes/two-line-sidebar.json`. Both paths are relative to `T3CODE_HOME` if you set it.
