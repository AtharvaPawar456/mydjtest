# Site CSS build

The site no longer uses the in-browser Tailwind CDN compiler. Styles come from the
prebuilt, minified `mainapp/static/mainapp/css/site.css`, which is committed so Render
needs no Node/npm.

**After adding or changing Tailwind classes in any template, rebuild and commit it:**

```sh
sh tools/build_css.sh        # Git Bash / macOS / Linux
```
```powershell
powershell -File tools/build_css.ps1   # Windows PowerShell
```

The first run downloads the Tailwind v3.4.17 standalone CLI into `tools/bin/` (gitignored).
Config: `tools/tailwind.config.js` (brand palette, `darkMode: 'class'`, Inter font).
Admin-entered HTML in the database can use Tailwind classes too; the build first runs
`tools/collect_db_classes.py`, which writes them to `tools/tailwind.safelist.txt` (committed).
If you add new classes in product/shop descriptions via the admin, rebuild.

Input: `tools/tailwind.input.css` (also declares the self-hosted Inter font).
