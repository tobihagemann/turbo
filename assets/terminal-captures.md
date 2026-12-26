# Terminal Captures

The [Claude Code mod guide](../docs/claude-code-mod.md) shows the mod as terminal windows (`mod-*.svg`) captured from a real session.

1. Run Claude Code in a scratch project inside a 124-column tmux pane (`tmux new-session -x 124`). Launch it with `claude --settings '{"theme":"dark"}'`, since the Auto theme can flip to light mid-session in a detached pane. Leave `/theme` alone: it rewrites the user's global setting. Seed the state the shot shows through prompts.
2. Read the pane back with `tmux capture-pane -p -e -N` and cut the frame to the lines the shot shows, starting below Claude Code's welcome header, which prints the version and the project path. For a shot of something transient, such as a spinner or a notice that times out, save a frame every half second while it runs and pick from those. A tool that clears the session does so as soon as the turn ends, so Claude's closing reply never lands in a frame: use the last frame before the clear, with the tool result and the spinner.
3. tmux reports a background only on cells that carry text, while the terminal paints a highlighted block, such as a submitted prompt, across its full width on every line. Set that background at the start of each of the block's lines and pad the lines to the pane width.
4. Strip OSC 8 hyperlinks, since they carry absolute paths and session URLs. Drop indicators specific to this machine, such as `← N agents` or an IDE's `[⧉ In <file>]` in the prompt. Remove them rather than blanking them, so the cursor stays beside the `❯`.
5. Replace `\e[39m` with `\e[38;2;196;196;196m`. freeze ignores the default-foreground reset, and the explicit color keeps the bold and background that a full `\e[0m` reset would end. freeze ignores the default-background reset too, so a highlight such as a selected dialog tab runs on to the end of its line: replace `\e[49m` with the window color, `\e[48;2;23;23;23m`. freeze also ignores reverse video, which marks a focused button, so replace `\e[7m` with an explicit background and foreground. Claude Code draws the prompt's cursor in reverse video too: drop the `\e[7m` that follows `❯` on the prompt line, so the shot shows no cursor block.
6. Render the frame with [freeze](https://github.com/charmbracelet/freeze):

   ```bash
   freeze <frame.ansi> --language ansi --window --padding 20,64,20,24 --border.radius 8 --line-height 1.3 --font.family "JetBrains Mono, ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" -o assets/mod-<name>.svg </dev/null
   ```

   With stdout redirected, freeze can block reading stdin, which `</dev/null` prevents. The font stack keeps freeze from embedding a 370 KB font. The wider right padding absorbs fallback fonts that run wider than JetBrains Mono.
7. freeze drops bold, so add `font-weight="bold"` to each `<tspan>` the frame sets bold. Bold starts at `\e[1m` and lasts across color changes until `\e[0m` or `\e[22m`. Strikethrough survives, but freeze puts its `text-decoration` on an empty `<tspan>` ahead of the text, so move it onto the `<tspan>` that follows.
8. freeze flows each line's `<tspan>`s one after another, so a glyph the font lacks, such as `⎿`, falls back to a font of another width and shifts everything after it on the line. Pin each `<tspan>` to its terminal column: give it an `x` of the line's `x` plus its zero-based column times one cell width, 0.6 times the font size. A viewer without JetBrains Mono falls back to a font whose cells run wider or narrower, so a pinned run would overlap the next or leave a gap. To hold each run to its columns, give each `<tspan>` of two or more columns a `textLength` of its column count times the cell width, with `lengthAdjust="spacing"`. Check the result in a browser, since `rsvg-convert` picks a font whose cells match and hides the drift. Take a screenshot with headless Chrome through the Bash tool (`dangerouslyDisableSandbox: true`), then read the image. Set the window size a little above the SVG's own width and height, and give the SVG as an absolute path:

   ```bash
   "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --force-device-scale-factor=2 --hide-scrollbars --window-size=<width>,<height> --screenshot=<out.png> file://<svg>
   ```
9. Confirm that `grep -E '/Users/|-Users-|/private/tmp/|file://|claude\.ai/code' assets/mod-*.svg` prints nothing. A Bash call in the shot prints the scratch project's absolute path, which encodes the user name as `-Users-<name>-`, so shorten that path in the frame before rendering.
