# text-util

A fast, zero-dependency command-line utility for converting text cases, analyzing character and word counts, running find-and-replace, transforming clipboard text, piping streams, and batch-renaming files.

## Download (No Python Required)
Download the standalone executable for your OS from the **Releases** tab on the right side of this GitHub page:
- **Windows:** `text-util-windows.exe`
- **macOS:** `text-util-macos`

### macOS Quick Setup
Because this binary is unsigned, macOS blocks downloaded executables on first run. After downloading, open Terminal in your Downloads folder and run:
```bash
chmod +x text-util-macos
xattr -d com.apple.quarantine text-util-macos
sudo mv text-util-macos /usr/local/bin/text-util
```
You can now run `text-util` from any folder.

### Windows Quick Setup
Download `text-util-windows.exe`, rename it to `text-util.exe`, and run it from PowerShell or Command Prompt (or move it into a folder on your Windows `PATH`):
```powershell
.\text-util.exe --snake "Hello World"
```
*(If Windows SmartScreen shows a warning on first run, click **More info** -> **Run anyway**.)*

## Usage Examples

### Case Conversions
```bash
text-util --upper "hello world"        # HELLO WORLD
text-util --lower "HELLO WORLD"        # hello world
text-util --title "the quick brown"    # The Quick Brown
text-util --snake "UserProfileID"      # user_profile_id
text-util --camel "user_profile_id"    # userProfileId
text-util --pascal "user-profile-id"   # UserProfileId
text-util --kebab "UserProfileID"      # user-profile-id
text-util --constant "apiBaseUrl"      # API_BASE_URL
text-util --slug "Café Déjà Vu! 2026"  # cafe-deja-vu-2026
```

### Text Stats & Occurrence Counting
```bash
# Breakdown of total characters, spaces, special characters, letters, digits, words, and lines
text-util --stats "Hello, World! 123"

# Count occurrences of a specific character or substring
text-util --count "a" "banana"                             # 3

# Count whole words only (case-insensitive)
text-util --count "error" -w -i "Error: fatal error log"   # 2
```

### Find & Replace
```bash
# Replace all matching substrings
text-util --replace "foo" "bar" "foo is foo"               # bar is bar

# Case-insensitive replacement
text-util --replace "hello" "Hi" -i "HELLO world"          # Hi world

# Regex replacement
text-util --replace "[0-9]+" "#" --regex "Item 42 costs 9" # Item # costs #

# Chain find & replace with case conversion
text-util --replace "draft" "final" --snake "Draft Report" # final_report
```

### Clipboard, Pipes & Batch File Renaming
```bash
# Read from clipboard, convert to kebab-case, and copy back to clipboard
text-util --kebab --paste --copy

# Inspect stats of whatever is currently on your clipboard
text-util --stats --paste

# Pipe text from another command
echo "Messy Title String" | text-util --snake

# Batch rename files (supports case conversion and --replace)
text-util --kebab --rename "My Final Resume.pdf" "Cover Letter.docx"
# Renamed: My Final Resume.pdf -> my-final-resume.pdf
# Renamed: Cover Letter.docx -> cover-letter.docx

text-util --replace "draft" "final" --rename "report_draft.pdf"
# Renamed: report_draft.pdf -> report_final.pdf
```

## License
Copyright (c) 2026 Evioghene Omuabor. All Rights Reserved.  
Compiled binaries are free to download and run. Copying, modifying, or redistributing the source code is prohibited without written permission. See [LICENSE](LICENSE) for full terms.