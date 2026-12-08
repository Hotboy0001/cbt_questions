"""
STANDARD HEIGHT INTERNATIONAL SCHOOL - OFFLINE CBT SYSTEM
Offline Bundle Compiler: Generates single self-contained offline_cbt.html
Zero CDNs, zero remote dependencies, zero external files required at runtime.
"""
import os
import re

def build_bundle():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    index_path = os.path.join(base_dir, "index.html")
    css_path = os.path.join(base_dir, "css", "style.css")
    js_dir = os.path.join(base_dir, "js")
    output_path = os.path.join(base_dir, "offline_cbt.html")

    print(f"Reading base template: {index_path}")
    with open(index_path, "r", encoding="utf-8") as f:
        html = f.read()

    print(f"Reading stylesheet: {css_path}")
    with open(css_path, "r", encoding="utf-8") as f:
        css = f.read()

    # Replace <link rel="stylesheet" href="css/style.css"> with inlined <style>
    style_tag = f"<style>\n{css}\n</style>"
    html = re.sub(r'<link\s+rel=["\']stylesheet["\']\s+href=["\']css/style\.css(?:\?[^"\']*)?["\']\s*>', lambda m: style_tag, html)

    # List of JS files in execution order
    js_files = [
        "curriculum.js",
        "paper_config.js",
        "question_bank_ss1.js",
        "question_bank_ss2.js",
        "question_bank_ss3.js",
        "question_bank_schema.js",
        "question_selector.js",
        "anti_cheat.js",
        "cbt_app.js"
    ]

    inlined_scripts = []
    for js_name in js_files:
        p = os.path.join(js_dir, js_name)
        print(f"Inlining script: {js_name} ({os.path.getsize(p):,} bytes)")
        with open(p, "r", encoding="utf-8") as f:
            code = f.read()
        # Avoid closing tag collision in scripts
        code = code.replace("</script>", "<\\/script>")
        inlined_scripts.append(f"<!-- Inlined {js_name} -->\n<script>\n{code}\n</script>")

    bundled_js = "\n\n".join(inlined_scripts)

    # Remove external script tags from html
    pattern = r'<!-- Local Offline Data & Application Scripts.*?\n(\s*<script\s+src=["\']js/[^"\']+["\']></script>\s*\n)+'
    html = re.sub(pattern, lambda m: f"<!-- Embedded Zero-Dependency Offline Application & Question Banks -->\n{bundled_js}\n", html, flags=re.DOTALL)

    print(f"Writing single self-contained offline application to: {output_path}")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"Successfully generated offline_cbt.html: {size_mb:.2f} MB")

if __name__ == "__main__":
    build_bundle()
