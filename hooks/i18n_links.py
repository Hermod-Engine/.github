"""Rewrite Markdown links to translated pages so they work on the MkDocs site.

The repository keeps trilingual sibling files (`page.md`, `page.zh.md`,
`page.fr.md`) with in-page language bars so that the same files render well on
GitHub. MkDocs core only rewrites same-locale `.md` links; links that carry a
locale suffix are left untouched and would 404 on the built site.

This hook computes the output URL of every local `.md` target for its locale
(`page/`, `zh/page/`, `fr/page/`) and rewrites the link relative to the page
being built. GitHub rendering is unaffected because the source files keep the
original links.

The post-build step copies `sitemap.xml` into every page directory. MkDocs
Material's preview loader resolves `sitemap.xml` against each
`<link rel="alternate">` URL, so translated pages otherwise request
`/zh/…/sitemap.xml` and log 404s in the browser console.
"""

import os
import posixpath
import re
import shutil

_MD_LINK = re.compile(r"\]\(([^)\s]+?\.md)(#[^)]*)?\)")
_HTML_ATTR = re.compile(r'(src|href)="([^"]+)"')
_LOCALES = ((".zh.md", "zh"), (".fr.md", "fr"), (".md", "en"))


def _split_locale(target):
    for suffix, locale in _LOCALES:
        if target.endswith(suffix):
            return target[: -len(suffix)], locale
    return target, "en"


def _output_url(base, locale):
    parts = [part for part in base.split("/") if part]
    if parts and parts[-1] == "index":
        parts = parts[:-1]
    if locale != "en":
        parts = [locale, *parts]
    return "/".join(parts)


def on_page_markdown(markdown, page, config, files):
    start = page.url.rstrip("/") or "."
    source_dir = posixpath.dirname(page.file.src_uri)

    def relative_url(target):
        resolved = posixpath.normpath(posixpath.join(source_dir, target))
        return posixpath.relpath(resolved, start=start)

    def replace(match):
        target, anchor = match.group(1), match.group(2) or ""
        if target.startswith(("http://", "https://", "mailto:", "#", "data:")):
            return match.group(0)
        resolved = posixpath.normpath(posixpath.join(source_dir, target))
        base, locale = _split_locale(resolved)
        url = _output_url(base, locale)
        if url == "":
            url = "."
        relative = posixpath.relpath(url, start=start)
        if not relative.endswith("/"):
            relative += "/"
        return f"]({relative}{anchor})"

    def replace_attr(match):
        attr, target = match.group(1), match.group(2)
        if target.startswith(("http://", "https://", "mailto:", "#", "data:")):
            return match.group(0)
        return f'{attr}="{relative_url(target)}"'

    markdown = _MD_LINK.sub(replace, markdown)
    return _HTML_ATTR.sub(replace_attr, markdown)


def on_post_build(config):
    site_dir = config["site_dir"]
    sitemap = os.path.join(site_dir, "sitemap.xml")
    if not os.path.isfile(sitemap):
        return
    for root, _dirs, files in os.walk(site_dir):
        if root == site_dir or "index.html" not in files:
            continue
        target = os.path.join(root, "sitemap.xml")
        if not os.path.exists(target):
            shutil.copyfile(sitemap, target)
