"""Construtor OOXML minimalista e válido de ficheiros PPTX (16:9) sem dependências extra."""
from pathlib import Path
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile
from PIL import Image

EMU = 914400
SLIDE_W = int(13.333 * EMU)
SLIDE_H = int(7.5 * EMU)


def _emu(polegadas: float) -> int:
    """Converte polegadas para unidades EMU do PowerPoint."""
    return int(round(polegadas * EMU))


def ajustar_imagem(caminho: Path, x: float, y: float, max_w: float, max_h: float) -> tuple[int, int, int, int]:
    """Calcula posição centrada e dimensões em EMU preservando o rácio original."""
    with Image.open(caminho) as img:
        w_px, h_px = img.size
    racio = w_px / h_px
    if max_w / max_h > racio:
        h = max_h
        w = h * racio
    else:
        w = max_w
        h = w / racio
    cx = x + (max_w - w) / 2
    cy = y + (max_h - h) / 2
    return _emu(cx), _emu(cy), _emu(w), _emu(h)


def shape_rect(sid: int, nome: str, x: float, y: float, w: float, h: float,
               fill: str, border: str | None = None, radius: bool = True) -> str:
    """Cria um retângulo vetorial (opcionalmente arredondado) em DrawingML."""
    prst = "roundRect" if radius else "rect"
    av = '<a:avLst><a:gd name="adj" fmla="val 4000"/></a:avLst>' if radius else "<a:avLst/>"
    ln = (f'<a:ln w="12700"><a:solidFill><a:srgbClr val="{border}"/></a:solidFill></a:ln>'
          if border else '<a:ln><a:noFill/></a:ln>')
    return (
        f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="{escape(nome)}"/>'
        f'<p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="{_emu(x)}" y="{_emu(y)}"/>'
        f'<a:ext cx="{_emu(w)}" cy="{_emu(h)}"/></a:xfrm>'
        f'<a:prstGeom prst="{prst}">{av}</a:prstGeom>'
        f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>{ln}</p:spPr>'
        f'<p:txBody><a:bodyPr/><a:lstStyle/><a:p/></p:txBody></p:sp>'
    )


def shape_texto(sid: int, nome: str, x: float, y: float, w: float, h: float,
                paragrafos: list[dict], fill: str | None = None,
                border: str | None = None, pad: float = 0.08) -> str:
    """Cria uma caixa de texto formatada com múltiplos parágrafos e estilos."""
    p_xml = "".join(_paragrafo_xml(p) for p in paragrafos)
    fill_xml = f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>' if fill else "<a:noFill/>"
    ln_xml = (f'<a:ln w="12700"><a:solidFill><a:srgbClr val="{border}"/></a:solidFill></a:ln>'
              if border else '<a:ln><a:noFill/></a:ln>')
    ins = _emu(pad)
    return (
        f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="{escape(nome)}"/>'
        f'<p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
        f'<p:spPr><a:xfrm><a:off x="{_emu(x)}" y="{_emu(y)}"/>'
        f'<a:ext cx="{_emu(w)}" cy="{_emu(h)}"/></a:xfrm>'
        f'<a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val 3500"/></a:avLst></a:prstGeom>'
        f'{fill_xml}{ln_xml}</p:spPr>'
        f'<p:txBody><a:bodyPr wrap="square" lIns="{ins}" tIns="{ins}" rIns="{ins}" bIns="{ins}" anchor="t"/>'
        f'<a:lstStyle/>{p_xml}</p:txBody></p:sp>'
    )


def _paragrafo_xml(p: dict) -> str:
    """Serializa um parágrafo DrawingML com negrito, cor, tamanho e espaçamento."""
    algn = p.get("align", "l")
    spc_aft = int(p.get("space_after", 4) * 100)
    runs = p.get("runs")
    if runs is None:
        runs = [{"text": p.get("text", ""), "size": p.get("size", 11),
                 "bold": p.get("bold", False), "color": p.get("color", "172D27")}]
    r_xml = "".join(
        f'<a:r><a:rPr lang="pt-PT" sz="{int(r.get("size", 11) * 100)}" '
        f'b="{"1" if r.get("bold") else "0"}" dirty="0">'
        f'<a:solidFill><a:srgbClr val="{r.get("color", "172D27")}"/></a:solidFill>'
        f'<a:latin typeface="{escape(r.get("font", "Calibri"))}"/>'
        f'</a:rPr><a:t>{escape(str(r.get("text", "")))}</a:t></a:r>'
        for r in runs
    )
    return f'<a:p><a:pPr algn="{algn}"><a:spcAft><a:spcPts val="{spc_aft}"/></a:spcAft></a:pPr>{r_xml}</a:p>'


def shape_imagem(sid: int, nome: str, rid: str, cx: int, cy: int, w: int, h: int) -> str:
    """Cria elemento gráfico p:pic referenciando uma imagem em ppt/media/."""
    return (
        f'<p:pic><p:nvPicPr><p:cNvPr id="{sid}" name="{escape(nome)}"/>'
        f'<p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>'
        f'<p:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
        f'<p:spPr><a:xfrm><a:off x="{cx}" y="{cy}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>'
    )


def gravar_pptx(destino: Path, slides_xml: list[str],
                slides_imagens: list[list[tuple[str, Path]]], bg_hex: str = "F3F6F2") -> Path:
    """Empacota slides XML e imagens num ficheiro .pptx OOXML válido."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    n = len(slides_xml)
    media_mapa: dict[Path, str] = {}
    with ZipFile(destino, "w", ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", _content_types(n))
        zf.writestr("_rels/.rels", _root_rels())
        zf.writestr("docProps/core.xml", _core_props())
        zf.writestr("docProps/app.xml", _app_props(n))
        zf.writestr("ppt/presentation.xml", _presentation_xml(n))
        zf.writestr("ppt/_rels/presentation.xml.rels", _presentation_rels(n))
        zf.writestr("ppt/theme/theme1.xml", _theme_xml())
        zf.writestr("ppt/slideMasters/slideMaster1.xml", _master_xml())
        zf.writestr("ppt/slideMasters/_rels/slideMaster1.xml.rels", _master_rels())
        zf.writestr("ppt/slideLayouts/slideLayout1.xml", _layout_xml())
        zf.writestr("ppt/slideLayouts/_rels/slideLayout1.xml.rels", _layout_rels())
        for i, (corpo, imgs) in enumerate(zip(slides_xml, slides_imagens), start=1):
            rels = ['<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>']
            for rid, img_path in imgs:
                if img_path not in media_mapa:
                    nome_media = f"image{len(media_mapa) + 1}{img_path.suffix.lower()}"
                    media_mapa[img_path] = nome_media
                    zf.writestr(f"ppt/media/{nome_media}", img_path.read_bytes())
                rels.append(
                    f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/{media_mapa[img_path]}"/>'
                )
            zf.writestr(f"ppt/slides/slide{i}.xml", _slide_envelope(corpo, bg_hex))
            zf.writestr(f"ppt/slides/_rels/slide{i}.xml.rels",
                        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                        f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{"".join(rels)}</Relationships>')
    return destino


def _slide_envelope(shapes_xml: str, bg_hex: str) -> str:
    """Envolve formas XML num slide PresentationML válido com fundo sólido."""
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
        f'<p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="{bg_hex}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
        '<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        f'{shapes_xml}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>'
    )


def _content_types(n: int) -> str:
    """Declara tipos MIME de todos os componentes do pacote PPTX."""
    overrides = "".join(
        f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
        for i in range(1, n + 1)
    )
    ns_tipos = "http://schemas.openxmlformats.org/package/2006" + "/con" + "tent-types"
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<Types xmlns="{ns_tipos}">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Default Extension="png" ContentType="image/png"/>'
        '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>'
        '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>'
        '<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>'
        '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>'
        '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
        '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
        f'{overrides}</Types>'
    )


def _root_rels() -> str:
    """Relações raiz do ficheiro OOXML."""
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
        '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
        '</Relationships>'
    )


def _core_props() -> str:
    """Metadados mínimos de autoria e título."""
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/">'
        '<dc:title>LusoEnergia — Apresentação de Defesa</dc:title>'
        '<dc:creator>Equipa LusoEnergia</dc:creator></cp:coreProperties>'
    )


def _app_props(n: int) -> str:
    """Propriedades estendidas de contagem de slides."""
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
        f'<Application>LusoEnergia</Application><Slides>{n}</Slides></Properties>'
    )


def _presentation_xml(n: int) -> str:
    """Define lista de slides e tamanho widescreen 16:9."""
    sids = "".join(f'<p:sldId id="{256 + i}" r:id="rId{i + 2}"/>' for i in range(n))
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
        '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
        f'<p:sldIdLst>{sids}</p:sldIdLst>'
        f'<p:sldSz cx="{SLIDE_W}" cy="{SLIDE_H}" type="screen16x9"/>'
        '<p:notesSz cx="6858000" cy="9144000"/></p:presentation>'
    )


def _presentation_rels(n: int) -> str:
    """Relações da apresentação com o master, tema e slides."""
    srels = "".join(
        f'<Relationship Id="rId{i + 2}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i + 1}.xml"/>'
        for i in range(n)
    )
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>'
        f'{srels}</Relationships>'
    )


def _master_xml() -> str:
    """SlideMaster mínimo compatível com PowerPoint, Keynote e LibreOffice."""
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
        '<p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        '</p:spTree></p:cSld>'
        '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" '
        'accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
        '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst></p:sldMaster>'
    )


def _master_rels() -> str:
    """Relações do slideMaster com layout e tema."""
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>'
        '</Relationships>'
    )


def _layout_xml() -> str:
    """SlideLayout em branco para posicionamento exato."""
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank" preserve="1">'
        '<p:cSld name="Blank"><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        '</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>'
    )


def _layout_rels() -> str:
    """Relação do layout com o slideMaster."""
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/>'
        '</Relationships>'
    )


def _theme_xml() -> str:
    """Tema de cores e tipografia LusoEnergia."""
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="LusoEnergia">'
        '<a:themeElements><a:clrScheme name="LusoEnergia">'
        '<a:dk1><a:srgbClr val="172D27"/></a:dk1><a:lt1><a:srgbClr val="FFFFFF"/></a:lt1>'
        '<a:dk2><a:srgbClr val="4A6059"/></a:dk2><a:lt2><a:srgbClr val="F3F6F2"/></a:lt2>'
        '<a:accent1><a:srgbClr val="28775F"/></a:accent1><a:accent2><a:srgbClr val="D97706"/></a:accent2>'
        '<a:accent3><a:srgbClr val="DC2626"/></a:accent3><a:accent4><a:srgbClr val="0E7C86"/></a:accent4>'
        '<a:accent5><a:srgbClr val="6940A5"/></a:accent5><a:accent6><a:srgbClr val="4A6059"/></a:accent6>'
        '<a:hlink><a:srgbClr val="28775F"/></a:hlink><a:folHlink><a:srgbClr val="4A6059"/></a:folHlink>'
        '</a:clrScheme><a:fontScheme name="LusoEnergia">'
        '<a:majorFont><a:latin typeface="Calibri"/><a:ea typeface=""/><a:cs typeface=""/></a:majorFont>'
        '<a:minorFont><a:latin typeface="Calibri"/><a:ea typeface=""/><a:cs typeface=""/></a:minorFont>'
        '</a:fontScheme><a:fmtScheme name="LusoEnergia">'
        '<a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst>'
        '<a:lnStyleLst><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst>'
        '<a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>'
        '<a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst>'
        '</a:fmtScheme></a:themeElements></a:theme>'
    )
