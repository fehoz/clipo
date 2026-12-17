# clipo
You copy something, then copy something else, and the first thing is gone. clipo keeps a list of what you copied, so you can get it back with one click.

## What you get

Leave clipo open in a corner of your screen. About every 700 milliseconds it checks the system clipboard, and whenever there is new text it adds it to the top of the list. Click any row and that text goes back on your clipboard, ready to paste.

That is the whole idea. A few extras make it comfortable to live with:

- **Search.** Type in the box at the top and the list narrows as you go.
- **Pin.** Pinned rows stay at the top and survive trimming and clearing.
- **Limit.** Choose how many unpinned entries to keep. The default is 50.
- **Pause.** Tick the box to stop recording, handy while handling secrets.
- **Preview.** The panel under the list shows the full text of the selected row, including line breaks.
- **Memory across restarts.** The list is written to disk when you close the window.

## Installing

You need Python 3.8+ with Tk. If you are on Debian or Ubuntu and Tk is missing, `sudo apt install python3-tk` fixes it. Nothing else to install.

```
python3 app.py
```

Prefer a single file? Take `clipo.pyz` from the Releases page and run `python3 clipo.pyz`.

## Everyday use

1. Start clipo and work as normal. Copy text in your browser, editor or terminal.
2. When you need an older item, switch to clipo and find it. Long entries are flattened to one line and shortened, so use search if you cannot spot it.
3. Click the row. The status line says "Copied back to the clipboard."
4. Paste into your target with the usual shortcut.

Copying the same text twice never produces two rows. The older row moves to the top and keeps its pin. Blank or whitespace-only text is ignored.

## Pinning

Select a row and press Pin / unpin, or hit Ctrl+P. A star appears in the first column. Pinned rows sort to the top whatever their age, and neither the Keep-last limit nor Clear unpinned will remove them. They are good for things you paste daily, such as an email signature, a shell command or a postal address.

## Keyboard shortcuts

| Keys | What it does |
|------|--------------|
| Ctrl+F | Focus the search box |
| Ctrl+P | Pin or unpin the selected row |
| Delete | Remove the selected row (with the list focused) |
| Esc | Empty the search box |

## How the list behaves

The list has two kinds of rows. Pinned rows come first, in the order they were last copied. Unpinned rows follow, newest on top. Searching looks inside the full text of each entry, not just the shortened preview you see, and ignores letter case. While a search is active the status line shows how many rows match out of the total stored.

Lowering the Keep last number takes effect straight away and drops the oldest unpinned rows beyond it. Raising it later does not bring them back.

## A tiny tour of a session

Copy a shell command from a tutorial, then a URL, then a paragraph from an email. Three rows appear, paragraph on top. Pin the shell command because you will need it again. Next day you reopen clipo and find the command still at the top, with yesterday's other items beneath it. Type the first few letters of the URL into the search box, click the match, and paste.

## Privacy: please read

A clipboard history is, by design, a log of everything you copy. That includes passwords from a password manager if you copy them as text. clipo keeps that log in a plain JSON file on your disk, without encryption.

What clipo does not do: it has no network code at all, and nothing leaves your machine. What you should do: tick Pause before copying sensitive material, delete rows you do not want kept, or press Clear unpinned. Many password managers also clear the clipboard after a short delay, and clipo will have recorded the text before that happens.

## Where the file lives

- Linux and macOS: `~/.config/clipo/history.json`
- Windows: `%APPDATA%\clipo\history.json`

It holds your limit setting and every entry, with the time each was copied. Deleting the file gives you a fresh start.

## Things clipo cannot do

- Only text. Images, files and rich formatting are not captured, because Tk exposes plain text only.
- No global hot key. Tk cannot register one, so you bring up the clipo window yourself.
- Polling means two copies made within a fraction of a second may register as one, with only the latest kept.
- On Linux under Wayland, the clipboard sometimes cannot be read while clipo is in the background, so entries may be missed. X11 and XWayland sessions behave better.
- The list is saved on a normal close. If the process is killed, recent entries can be lost.
- Very large copied texts (many megabytes) are stored in full, which makes the file big.

## FAQ

**Why does clicking a row not paste it?** Pasting into another program requires simulating key presses, which tkinter cannot do portably. clipo only puts text on the clipboard.

**I clicked a row and the order did not change.** That is deliberate. Using an entry from the list does not count as a new copy.

**Can I raise the limit past 500?** Not from the spinbox, which stops at 500. The limit is stored in the JSON file under the key `limit`, and you can edit it there while clipo is closed.

## Next on the list

- Optional encryption of the history file.
- Ignore rules for copies that come from certain patterns.
- Export of the list as plain text.

## License

MIT.
