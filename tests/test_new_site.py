"""The new site builds into any folder and works from a sub-path such as /new/."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("build", Path(__file__).parent.parent / "new-site/build.py")
site = importlib.util.module_from_spec(spec)
spec.loader.exec_module(site)


def test_build(tmp_path):
    out = tmp_path / "new"
    site.build(out)
    home = (out / "index.html").read_text()
    assert home.index('#research">research') < home.index('#bio">bio')
    assert "♥" not in home
    assert home.index('<h2 id="research">') < home.index('<h2 id="bio">')
    assert home.index('tips/">tips') < home.index("google scholar") < home.index("<article>")
    assert "Thoughts on research" not in (out / "blog/index.html").read_text()
    for page in ["blog/index.html", "tips/index.html", "blog/posts/debt-review/index.html",
                 "tips/msc-advice/index.html", "maximalism/index.html", "bio/index.html", "max.jpg"]:
        assert (out / page).exists(), page
    post = (out / "blog/posts/debt-review/index.html").read_text()
    assert 'href="../../../style.css"' in post
    assert 'href="/' not in post and 'src="/' not in post
