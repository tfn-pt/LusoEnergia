"""Testes de exclusão do pacote de entrega."""
from zipfile import ZipFile
from lusoenergia.package import criar_pacote, ficheiros_entrega


def test_pacote_exclui_raw_ambientes_e_inclui_build(tmp_path):
    """Inclui código e build estático, sem dados raw nem node_modules."""
    (tmp_path / "src/lusoenergia").mkdir(parents=True)
    (tmp_path / "data/raw").mkdir(parents=True)
    (tmp_path / "dashboard/dist/assets").mkdir(parents=True)
    (tmp_path / "dashboard/node_modules/pkg").mkdir(parents=True)
    (tmp_path / "src/lusoenergia/app.py").write_text("x", encoding="utf-8")
    (tmp_path / "data/raw/secret.txt").write_text("x", encoding="utf-8")
    (tmp_path / "dashboard/dist/index.html").write_text("x", encoding="utf-8")
    (tmp_path / "dashboard/node_modules/pkg/a.js").write_text("x", encoding="utf-8")
    ficheiros = ficheiros_entrega(tmp_path)
    assert any(p.name == "app.py" for p in ficheiros)
    assert any(p.name == "index.html" for p in ficheiros)
    assert not any("raw" in p.parts or "node_modules" in p.parts for p in ficheiros)
    pacote = criar_pacote(tmp_path)
    with ZipFile(pacote) as zipfile:
        nomes = zipfile.namelist()
    assert "src/lusoenergia/app.py" in nomes
    assert "dashboard/dist/index.html" in nomes
    assert not any("data/raw" in n or "node_modules" in n for n in nomes)
