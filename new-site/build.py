# /// script
# requires-python = ">=3.11"
# dependencies = ["markdown", "pyyaml"]
# ///
"""Build the static site into ./dist.

Usage: uv run build.py [out_dir]

Posts are markdown files with YAML front matter (title, date, optional aliases):
content/blog/*.md, content/tips/*.md, and standalone pages in content/pages/*.md.
The home page text is HOME below. Everything in static/ is copied as is.
"""
import shutil
import sys
from pathlib import Path

import markdown
import yaml

ROOT = Path(__file__).parent
SITE_NAME = "Max Davy"
INSPIRATION = "https://potato.cheap"

# section slug -> (title, intro, url prefix for its posts, html appended to each post)
SUBSCRIBE = """
<h3>subscribe</h3>
<p>Get notified when I publish new posts. Unsubscribe anytime.</p>
<form class="subscribe" action="https://buttondown.email/api/emails/embed-subscribe/daxmavy" method="post" target="_blank">
  <label for="bd-email">Email address:</label>
  <input type="email" name="email" id="bd-email" placeholder="you@example.com" required>
  <button type="submit">Subscribe</button>
</form>
"""
SECTIONS = {
    "blog": ("Blog", "Thoughts on research, writing, and ideas.", "blog/posts/", SUBSCRIBE),
    "tips": ("Tips", "Opinionated advice, mostly for students.", "tips/", ""),
}

# old address -> new address, for pages that became sections of the home page
REDIRECTS = {"bio/": "#bio", "research/": "#research"}

HOME = """
<img class="photo" src="{up}max.jpg" width="900" height="1200" alt="Max Davy standing under a flowering magnolia tree in a garden">
<h1>{name}</h1>
<p>Oxford Internet Institute, University of Oxford</p>
<p><a href="https://scholar.google.com/citations?user=QS6E49AAAAAJ&amp;hl=en&amp;oi=ao">Google Scholar</a> ⚬ <a href="https://github.com/daxmavy">GitHub</a> ⚬ <a href="https://www.linkedin.com/in/maxdavy/">LinkedIn</a></p>

<p>Hi, I’m Max! I’m studying a DPhil in Social Data Science at the Oxford Internet Institute in the University of Oxford. I’m supervised by <a href="https://paulrottger.com/">Paul Röttger</a>, <a href="https://www.oii.ox.ac.uk/people/profiles/scott-hale/">Scott Hale</a> and <a href="https://www.jakobfoerster.com/">Jakob Foerster</a>. I am supported by the <a href="https://www.oii.ox.ac.uk/about/giving/the-shirley-scholars-fund/">Shirley Scholarship</a> and a studentship from the <a href="https://bold-lab.ai/">BOLD lab</a>.</p>
<p>LLM-powered agentic systems are proliferating. We do not know enough about what the world might look like in five years, what we want it to look like, or how we can get there. I aim to produce technical research and evaluations which meaningfully improve our collective ability to guide these changes positively.</p>
<p>I enjoy board games, trivia, rowing, watching Only Connect and chasing down dog owners on the street to say hi to their dogs! I also have a large range of intellectual interests (<a href="#random-interests">list here</a>) that I am trying to avoid being distracted by.</p>
<p>Please reach out if:</p>
<ul>
  <li>You would like to collaborate</li>
  <li>You’ve spotted a mistake in my work / have other feedback (<a href="https://forms.gle/53B2FzPFPJfiPNtEA">anonymous feedback form</a>)</li>
  <li>You want advice on applying to Oxford DPhil or MSc programmes (especially if you’re coming from a non-traditional background and/or did not go to a fancy university for undergraduate) &mdash; see my <a href="{up}tips/">tips</a></li>
  <li>You have a friendly dog in the Oxford area in need of a walk or a scratch</li>
</ul>

<h2 id="bio">bio</h2>
<p><em>Last updated 2026-09-12</em></p>
<p>I studied a <strong>Bachelors of Science (Advanced Mathematics)</strong>, double-majoring in Mathematics and Computer Science at the University of Sydney, including an <strong>Honours year in Applied Mathematics</strong> (translation for non-Australians: this is an additional research year tacked onto the end of an undergraduate degree). My Honours thesis was on Discrete Morse Theory.<sup><a href="#fn1">1</a></sup></p>
<p>I then worked for ~5 years, first at Atlassian (in their Ecosystem team), and then at Canva (in their Trust &amp; Safety team). I had a great time and learned a lot about how to solve real-world problems with data at scale, and how to get stuff done.</p>
<p>However, the academic itch never left, so I studied a <strong>MSc in Social Data Science</strong> at the University of Oxford. I was lucky enough to get into the <strong>DPhil in Social Data Science</strong>, supported by the <a href="https://www.oii.ox.ac.uk/about/giving/the-shirley-scholars-fund/">Shirley Scholarship</a> (from the OII) and the <a href="https://bold-lab.ai/">BOLD Lab</a>. I will start in Oct 2026, and am part of Exeter College.</p>
<p>Effective altruism has influenced me for a long time, primarily because it takes seriously the imperative for people to do good with their life (especially those with more resources), and to try to do so in a carefully considered manner. I think AI is likely to be transformative. It is important for it to go well, and I am concerned that capability gains are outstripping safety gains.</p>
<p>Some quick takes:</p>
<ul>
  <li>My theory of change is that independent<sup><a href="#fn2">2</a></sup> and high-quality safety research and evaluations can a) make a co-ordinated slowdown more likely, b) make AI safer, and c) improve the quality and efficacy of regulations.</li>
  <li>I do not think that addressing already-realised harms and possible future harms are mutually exclusive or in conflict except in some rare edge cases.</li>
  <li>I think that the ‘we are in a great power struggle with China and thus need to kick off the arms race and throw safety to the wind’ argument is dangerous for many reasons, and I have been quite shocked by the seeming consensus among American elites (of all political persuasions) on this point.</li>
</ul>
<h3 id="contact">contact</h3>
<ul>
  <li>Personal: {{firstname}}.{{lastname}}98@gmail.com</li>
  <li>Oxford email: {{firstname}}.{{lastname}}@oii.ox.ac.uk</li>
</ul>

<h2 id="research">research</h2>
<p>My focus is on forward-looking research which studies phenomena which seem likely to occur within the next 1-2 years.</p>
<p>I am currently interested in:</p>
<ul>
  <li>training agents to explain themselves honestly even when they are otherwise misaligned</li>
  <li>the effect of AI on epistemic practices</li>
  <li>alignment science (especially whether the instrumental convergence thesis is relevant to modern AI)</li>
  <li>ways in which LLM-powered agents do not act like rational agents</li>
  <li>the consequences of the fact that agents’ context (and therefore their perception of the world) can be arbitrarily manipulated</li>
  <li>whether and when misalignment propensity evaluations are useful</li>
</ul>
<p>However, my research interests are not set in stone. If it is novel or forward-looking, addresses an important problem, and is related to AI safety, I am likely interested!</p>

<h3 id="publications">publications</h3>
<ul>
  <li><a href="https://dsa-observatory.eu/2026/01/08/the-metrics-were-missing-in-dsa-content-moderation-transparency/">The Missing Metrics in DSA Content Moderation Transparency</a><br><span class="date">2026-01 · DSA Observatory</span>
    <details><summary>abstract</summary>The Digital Services Act makes platform transparency reporting mandatory and standardised, but the metrics it requires still fall short of what is needed for real accountability. Counts of removals and appeals alone cannot tell us whether content moderation systems are accurate, proportionate, or effective, making the absence of evaluation metrics such as precision and recall increasingly difficult to justify under the DSA’s risk-based logic. While these metrics are unlikely to surface in baseline transparency reports under Articles 15 and 24, the post argues they may yet emerge through heightened scrutiny of the largest online platforms and search engines (VLOPSEs), as regulatory expectations take shape through enforcement, systemic risk reporting, audits, and related obligations.</details></li>
  <li><a href="https://doi.org/10.1109/MWC.001.2000250">Computational Models of Human Decision-Making with Application to the Internet of Everything</a><br><span class="date">2021 · IEEE Wireless Communications, 28(1), 152–159</span>
    <details><summary>abstract</summary>This paper presents computational models of human decision-making and their applications to IoT systems. We explore how understanding human behavioral patterns can inform the design of more effective and user-centered Internet of Everything architectures. Co-authored with <a href="https://etit.ruhr-uni-bochum.de/en/lts/team/prof-dr-ing-setareh-maghsudi/">Setareh Maghsudi</a>.</details></li>
</ul>

<h3 id="funding">funding</h3>
<p>AI research is unfortunately expensive. Additional funding thus meaningfully increases my ability to conduct impactful and high-quality research. I’m grateful to the following organisations for their support:</p>
<ul>
  <li>2026: Oxford Internet Institute (~£100k)</li>
  <li>2026: British Open-Ended Learning &amp; Discovery lab (~£66k)</li>
  <li>2026: Lyceum (~£700)</li>
  <li>2026: Mercor (~50k USD)</li>
</ul>
<p>All of my funding sources are disclosed above. External funding does not dictate what topics I pursue.<sup><a href="#fn3">3</a></sup></p>
<p>Please reach out if you’d like to collaborate on exciting and impactful research, and/or provide support!</p>

<h3 id="random-interests">random interests</h3>
<ul>
  <li>What causes people to change their beliefs</li>
  <li>How people (and/or agents!) model one another’s cognitive processes</li>
  <li>Philosophical aspects of language models (see these two articles <a href="https://arxiv.org/abs/2401.03910">1</a> <a href="https://arxiv.org/abs/2405.03207">2</a>)</li>
  <li>Forced choice and Bradley-Terry/multinomial logit vs scalar measurements</li>
  <li>Extensions of <a href="https://arxiv.org/pdf/2301.09633">prediction-powered inference</a></li>
  <li>Measuring hard-to-measure concepts</li>
  <li>Information flows &amp; decision-making inside organisations &amp; shocks to organisations</li>
  <li>Algorithm design (think LeetCode but for fun)</li>
  <li>Computational social choice; mechanism design; algorithmic game theory</li>
  <li>Network science</li>
  <li>Behavioural embeddings for clickstream data</li>
  <li>Effective altruism</li>
  <li>Quant interview-style brainteasers</li>
  <li>What is the possible social justification for credit cards with interest rates as the primary revenue driver (spoiler: I don’t think there is one)</li>
</ul>

<hr>
<ol class="date">
  <li id="fn1">This provides a way to meaningfully define a gradient flow on a graph (yes, nodes and edges) so that powerful methods from smooth manifolds transfer across directly! If you have been successfully nerdsniped and have a maths background, <a href="https://radon.mat.univie.ac.at/~slc/s/s48forman.pdf">check this out</a>.</li>
  <li id="fn2">I am wary of the <a href="{up}maximalism/">maximalist</a> and overly big-brained logics that can lead people to work inside frontier labs.</li>
  <li id="fn3">In fact, it often enables me to pursue exciting topics that I’d otherwise be unable to investigate!</li>
</ol>
"""

PAGE = """<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8">
    <title>{title}</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="author" content="{name}">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Playpen+Sans:wght@400&family=Rubik+Doodle+Shadow&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="{up}style.css">
  </head>
  <body>
    <main>
      <aside>
        <ul>
          <li><a href="{up}#research">research</a></li>
          <li><a href="{up}#bio">bio</a></li>
          <li><a href="{up}blog/">blog</a></li>
          <li><a href="{up}tips/">tips</a></li>
        </ul>
      </aside>
      <article>
{body}
      </article>
      <footer>
        Inspired / copied from <a href="{inspiration}">potato.cheap</a>
      </footer>
    </main>
  </body>
</html>
"""


def write(out: Path, rel: str, title: str, body: str) -> None:
    """Render one page. `rel` is its path inside the site, e.g. 'blog/index.html'.

    `body` may use {up} for the relative path back to the site root. Links and images
    that start with "/" are rewritten the same way, so the site works from any folder.
    """
    up = "../" * rel.count("/") or "./"
    body = body.replace("{up}", up).replace('href="/', f'href="{up}').replace('src="/', f'src="{up}')
    path = out / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(PAGE.format(title=title, name=SITE_NAME, up=up, inspiration=INSPIRATION, body=body))


def load(path: Path) -> tuple[dict, str]:
    """Read a markdown file: returns (front matter, body rendered as HTML)."""
    _, front, text = path.read_text().split("---\n", 2)
    html = markdown.Markdown(extensions=["extra", "smarty", "sane_lists"]).convert(text)
    return yaml.safe_load(front), html


def redirect(out: Path, rel: str, target: str) -> None:
    """Leave a page at an old address that sends visitors to `target`."""
    write(out, rel, SITE_NAME, f'<meta http-equiv="refresh" content="0; url={target}">\n'
                              f'<p>This page has moved <a href="{target}">here</a>.</p>')


def build(out: Path) -> None:
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(ROOT / "static", out)
    write(out, "index.html", SITE_NAME, HOME.replace("{name}", SITE_NAME).replace("{{", "{").replace("}}", "}"))
    for old, new in REDIRECTS.items():
        redirect(out, f"{old}index.html", "{up}" + new)

    for path in sorted((ROOT / "content/pages").glob("*.md")):
        meta, html = load(path)
        heading = "" if meta.get("hide_title") else f"<h1>{meta['title']}</h1>\n"
        write(out, f"{path.stem}/index.html", f"{meta['title']} · {SITE_NAME}",
              f'{heading}{html}\n<p><a href="{{up}}">← home</a></p>')

    for slug, (title, intro, prefix, extra) in SECTIONS.items():
        posts = sorted(((*load(p), p.stem) for p in (ROOT / "content" / slug).glob("*.md")),
                       key=lambda post: str(post[0]["date"]), reverse=True)
        items = []
        for meta, html, stem in posts:
            url = f"{prefix}{stem}/"
            date = meta["date"].strftime("%-d %B %Y")
            write(out, f"{url}index.html", f"{meta['title']} · {SITE_NAME}",
                  f'<h1>{meta["title"]}</h1>\n<p class="date">{date}</p>\n{html}\n{extra}'
                  f'<p><a href="{{up}}{slug}/">← {slug}</a></p>')
            for alias in meta.get("aliases", []):
                redirect(out, f"{alias.strip('/')}/index.html", "{up}" + url)
            items.append(f'  <li><a href="{{up}}{url}">{meta["title"]}</a> <span class="date">{date}</span></li>')
        write(out, f"{slug}/index.html", f"{title} · {SITE_NAME}",
              f"<h1>{slug}</h1>\n<p>{intro}</p>\n<ul>\n" + "\n".join(items) + '\n</ul>\n<p><a href="{up}">← home</a></p>')


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist")
    print("built")
