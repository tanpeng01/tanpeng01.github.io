import re, sys

src_path = sys.argv[1] if len(sys.argv) > 1 else "raw.html"
out_path = sys.argv[2] if len(sys.argv) > 2 else "clean.html"

src = open(src_path, encoding="utf-8").read()

m = re.search(r'<meta\s+charset="utf-8"', src)
if not m:
    sys.exit("marker not found")

body = src[m.start():]
body = re.sub(r'\s*data-inspector-id="[^"]*"', "", body)
body = re.sub(r'<script[^>]*src="https://lf\d[^"]*"[^>]*>\s*</script>', "", body)

head = '<!DOCTYPE html>\n<html lang="en">\n<head>\n'
out = head + body
open(out_path, "w", encoding="utf-8", newline="\n").write(out)
print("ok", len(out))
