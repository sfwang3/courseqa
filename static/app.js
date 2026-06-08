document.addEventListener('DOMContentLoaded', function () {
    const queryInput = document.getElementById('queryInput');
    const searchBtn = document.getElementById('searchBtn');
    const methodSelect = document.getElementById('methodSelect');
    const topKInput = document.getElementById('topKInput');
    const minScoreInput = document.getElementById('minScoreInput');
    const resultArea = document.getElementById('resultArea');
    const compareBtn = document.getElementById('compareBtn');
    const batchBtn = document.getElementById('batchBtn');
    const batchInput = document.getElementById('batchInput');
    const batchResult = document.getElementById('batchResult');

    searchBtn.addEventListener('click', doSearch);
    queryInput.addEventListener('keydown', function (e) { if (e.key === 'Enter') doSearch(); });

    compareBtn.addEventListener('click', function () {
        const query = queryInput.value.trim();
        if (!query) { alert('请先输入查询问题'); return; }
        const top_k = parseInt(topKInput.value) || 5;
        const min_score = parseFloat(minScoreInput.value) || 0;
        resultArea.innerHTML = '<div class="result-placeholder">正在对比三种方法...</div>';
        fetch(`/query/compare?query=${encodeURIComponent(query)}&top_k=${top_k}&min_score=${min_score}`)
            .then(r => r.json())
            .then(data => {
                let html = '<div class="compare-results">';
                const methods = [
                    { key: 'tfidf', label: 'TF-IDF', cls: 'method-tfidf' },
                    { key: 'count', label: 'Count', cls: 'method-count' },
                    { key: 'bm25', label: 'BM25', cls: 'method-bm25' }
                ];
                methods.forEach(m => {
                    const res = data.results[m.key];
                    html += `<div class="compare-card"><h3><span class="method-tag ${m.cls}">${m.label}</span></h3>`;
                    if (res.error) { html += `<p style="color:red">${res.error}</p>`; }
                    else if (res.hit_count === 0) { html += `<p style="color:#999">无结果</p>`; }
                    else {
                        res.hits.forEach(h => {
                            html += `<div class="hit"><strong>${h.score.toFixed(4)}</strong> [${h.doc}] ${h.text}</div>`;
                        });
                    }
                    html += '</div>';
                });
                html += '</div>';
                resultArea.innerHTML = html;
            })
            .catch(e => { resultArea.innerHTML = `<div class="msg-box">请求失败：${e.message}</div>`; });
    });

    batchBtn.addEventListener('click', function () {
        const text = batchInput.value.trim();
        if (!text) { alert('请输入要批量检索的问题'); return; }
        const queries = text.split('\n').map(s => s.trim()).filter(s => s);
        if (queries.length === 0) return;
        const top_k = parseInt(topKInput.value) || 5;
        const method = methodSelect.value;
        const min_score = parseFloat(minScoreInput.value) || 0;
        batchResult.innerHTML = '<p>批量检索中...</p>';
        fetch('/query/batch', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ queries, top_k, method, min_score })
        })
            .then(r => r.json())
            .then(data => {
                let html = `<p><strong>共 ${data.total} 个问题，检索完成：</strong></p>`;
                data.results.forEach(r => {
                    html += `<div class="result-card"><div class="header"><strong>Q: ${r.query}</strong></div>`;
                    if (r.error) { html += `<p style="color:red">${r.error}</p>`; }
                    else if (r.hit_count === 0) { html += `<p style="color:#999">未找到相关内容</p>`; }
                    else {
                        r.hits.forEach(h => {
                            html += `<div class="hit"><strong>${h.score.toFixed(4)}</strong> [${h.doc}] ${h.text}</div>`;
                        });
                    }
                    html += '</div>';
                });
                batchResult.innerHTML = html;
            })
            .catch(e => { batchResult.innerHTML = `<div class="msg-box">批量检索失败：${e.message}</div>`; });
    });

    function doSearch() {
        const query = queryInput.value.trim();
        if (!query) { alert('请输入查询问题'); return; }
        const method = methodSelect.value;
        const top_k = parseInt(topKInput.value) || 5;
        const min_score = parseFloat(minScoreInput.value) || 0;
        resultArea.innerHTML = '<div class="result-placeholder">正在检索...</div>';
        fetch(`/query?query=${encodeURIComponent(query)}&top_k=${top_k}&method=${method}&min_score=${min_score}`)
            .then(r => r.json())
            .then(data => {
                if (data.message) {
                    resultArea.innerHTML = `<div class="msg-box">${data.message}</div>`;
                    return;
                }
                if (data.hit_count === 0) {
                    resultArea.innerHTML = '<div class="result-placeholder">未找到相关内容</div>';
                    return;
                }
                const methodLabels = { tfidf: 'TF-IDF', count: 'Count', bm25: 'BM25' };
                const methodCls = { tfidf: 'method-tfidf', count: 'method-count', bm25: 'method-bm25' };
                let html = `<p style="margin-bottom:10px;color:#666;font-size:14px">检索方法：<span class="method-tag ${methodCls[method] || ''}">${methodLabels[method] || method}</span> &nbsp; 命中 ${data.hit_count} 条</p>`;
                data.hits.forEach(h => {
                    const pct = Math.min(h.score * 100, 100);
                    html += `<div class="result-card"><div class="header"><span class="method-tag ${methodCls[method] || ''}">${(methodLabels[method] || method)}</span><span class="meta">${h.doc} 第${h.pid}段 · 分数 ${h.score.toFixed(4)}</span></div><div class="content">${h.text}</div><div class="score-bar"><div class="fill" style="width:${pct}%"></div></div></div>`;
                });
                resultArea.innerHTML = html;
            })
            .catch(e => { resultArea.innerHTML = `<div class="msg-box">请求失败：${e.message}</div>`; });
    }
});
