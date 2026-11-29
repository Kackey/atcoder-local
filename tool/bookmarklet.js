/* atcoder-local bookmarklet
 * Extracts the problem name, time limit and sample cases from the open problem page
 * (a single problem page or the print page) and copies them to the clipboard as JSON.
 * Nothing is sent to any server. Convert it to a javascript: URL with `atc bookmarklet`.
 */
(function () {
  var m = location.pathname.match(/\/contests\/([^\/]+)/);
  var contest = m ? m[1] : '';
  var headingText = function (h) {
    var t = '';
    for (var i = 0; i < h.childNodes.length; i++) {
      if (h.childNodes[i].nodeType === 3) { t += h.childNodes[i].nodeValue; }
    }
    return t.trim();
  };
  var collect = function (root) {
    var list = [];
    if (!root) { return list; }
    var heads = root.querySelectorAll('h3');
    for (var i = 0; i < heads.length; i++) {
      var title = headingText(heads[i]);
      /* The Japanese labels match AtCoder's Japanese page headings; keep them. */
      if (!/^(入力例|出力例|Sample Input|Sample Output)/.test(title)) { continue; }
      var pre = heads[i].parentNode.querySelector('pre');
      if (pre) { list.push({ title: title, body: pre.textContent }); }
    }
    return list;
  };
  var tasks = [];
  var statements = document.querySelectorAll('#task-statement');
  for (var i = 0; i < statements.length; i++) {
    var st = statements[i];
    var h2 = st.parentNode.querySelector('span.h2');
    var title = (h2 ? h2.textContent : document.title).trim().split('\n')[0].trim();
    var limit = null;
    var prev = st.previousElementSibling;
    while (prev && limit === null) {
      /* "実行時間制限" is the Japanese page's label for "Time Limit"; keep it. */
      var lm = prev.textContent.match(/(実行時間制限|Time Limit)\s*:\s*([\d.]+)\s*sec/);
      if (lm) { limit = parseFloat(lm[2]); }
      prev = prev.previousElementSibling;
    }
    var samples = collect(st.querySelector('.lang-ja'));
    if (samples.length === 0) { samples = collect(st.querySelector('.lang-en') || st); }
    if (samples.length > 0) { tasks.push({ title: title, time_limit: limit, samples: samples }); }
  }
  if (tasks.length === 0) {
    alert('atcoder-local: No sample cases found. Run this on a problem page or the print page.');
    return;
  }
  var json = JSON.stringify({ source: 'atcoder-local', url: location.href, contest: contest, tasks: tasks });
  var names = tasks.map(function (t) { return t.title.split(' - ')[0]; }).join(', ');
  var done = function () {
    alert('atcoder-local: Copied ' + tasks.length + ' problem(s) from ' + contest + ' (' + names + '). Run "atcoder: import" in VS Code.');
  };
  var fallback = function () {
    var ta = document.createElement('textarea');
    ta.value = json;
    document.body.appendChild(ta);
    ta.select();
    document.execCommand('copy');
    document.body.removeChild(ta);
    done();
  };
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(json).then(done, fallback);
  } else {
    fallback();
  }
})();
