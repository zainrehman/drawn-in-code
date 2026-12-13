import base64, pathlib
H = pathlib.Path(__file__).resolve().parent
css = ""
for fam, w, f in [("VT323", 400, "vt323-latin-400-normal.woff2"), ("IBM Plex Mono", 500, "ibm-plex-mono-latin-500-normal.woff2"), ("Oswald", 600, "oswald-latin-600-normal.woff2")]:
    b = base64.b64encode((H / "fonts" / f).read_bytes()).decode()
    css += f'@font-face{{font-family:"{fam}";font-weight:{w};src:url(data:font/woff2;base64,{b}) format("woff2")}}\n'
(H / "scene.html").write_text((H / "scene.src.html").read_text().replace("/*FONTS*/", css))
print("built scene.html")
