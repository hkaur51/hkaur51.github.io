"""Builds the GitHub Pages copy of the portfolio from the artifact's source (index.src.html) and a data snapshot."""
import json, re, shutil, os
R = '/home/claude/portfolio-hk'; S = '/home/claude/site'
BASE = 'https://harsimratkaur.com/'
media = json.load(open('/home/claude/portfolio-hk/_src/media_map.json'))
data = json.load(open(f'{R}/_src/data.json'))
txt = json.dumps(data).replace('https://hkaur51.github.io/portfolio-hk/', 'https://harsimratkaur.com/').replace('https://hkaur51.github.io/', 'https://harsimratkaur.com/')
txt = re.sub(r'/_blob/([A-Za-z0-9]+)', lambda m: BASE + media[m.group(1)], txt)  # links to uploaded files
data = json.loads(txt)
s = open(f'{S}/index.src.html').read()
s = s.replace('__BOXES__', open('/home/claude/thread_boxes.json').read().strip()).replace('__WIDE__', open('/home/claude/img/wide_geo.json').read().strip())
old = "const blob = id => id ? '/_blob/' + encodeURIComponent(id) : '';"
assert old in s
s = s.replace(old, "const blob = id => id ? ((window.__MEDIA || {})[id] || '') : '';")
shim = '<script>\nwindow.__STATIC = true;\nwindow.__MEDIA = ' + json.dumps(media) + ';\nwindow.__DATA = ' + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + ''';
(() => {
  const doc = p => ({
    onSnapshot(cb) { setTimeout(() => { const d = window.__DATA[p]; cb({ exists: !!d, data: () => JSON.parse(JSON.stringify(d || {})), metadata: { fromCache: false } }); }, 0); return () => {}; },
    async get() { const d = window.__DATA[p]; return { exists: !!d, data: () => d }; },
    async set() {}
  });
  window.claude = { use: async n => n === 'db' ? { doc } : null };
})();
</script>
'''
i = s.index('<script>\n{')
s = s[:i] + shim + s[i:]
s = s.replace('<head>', '<head>\n<meta name="description" content="Dentist, Johns Hopkins public health researcher and health tech operator who loves solving healthcare problems.">\n<meta property="og:type" content="website">\n<meta property="og:url" content="https://harsimratkaur.com/">\n<meta property="og:title" content="Dr. Harsimrat Kaur, MSPH, BDS">\n<meta property="og:description" content="Dentist, Johns Hopkins public health researcher and health tech operator who loves solving healthcare problems.">\n<meta property="og:image" content="https://harsimratkaur.com/og.jpg?v=3">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:image" content="https://harsimratkaur.com/og.jpg?v=3">', 1)
open(f'{R}/index.html', 'w').write(s)
for f in ['sleeve.jpg', 'bg-tall-v3.jpg', 'bg-wide-v3.jpg', 'me-still-v1.webp', 'me-v1.webp', 'phone.webp', 'folder-movers.webp', 'about-street.webp', 'gtm-card.webp', 'resume.pdf', 'wht-card.jpg', 'name-tall-v2.png', 'name-wide-v2.png']:
    shutil.copy(f'{S}/{f}', f'{R}/{f}')
for d in ['fonts', 'manifesto']:
    if os.path.exists(f'{R}/{d}'): shutil.rmtree(f'{R}/{d}')
    shutil.copytree(f'{S}/{d}', f'{R}/{d}')
open(f'{R}/.nojekyll', 'w').write('')
print('built', len(s))
