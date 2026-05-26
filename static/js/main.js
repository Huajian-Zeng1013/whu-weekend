/**
 * WHU Weekend · 全局 JavaScript
 * Toast · 收藏 · 导航栏
 */

/* ── Toast ─────────────────────────────── */
function showToast(message, category) {
    var toastEl = document.getElementById('liveToast');
    var toastBody = document.getElementById('toastBody');
    if (!toastEl || !toastBody) return;

    var bgMap = {
        success: '#065f46',
        danger: '#991b1b',
        info: '#1e3a5f',
        warning: '#92400e',
    };
    toastEl.style.backgroundColor = bgMap[category] || '#1f2937';
    toastBody.textContent = message;

    var toast = bootstrap.Toast.getOrCreateInstance(toastEl, { delay: 3500 });
    toast.show();
}

/* ── 收藏按钮 ──────────────────────────── */
document.addEventListener('click', function (e) {
    var btn = e.target.closest('.btn-fav');
    if (!btn) return;

    var spotId = btn.dataset.spotId;
    if (!spotId) return;

    fetch('/spot/' + spotId + '/favorite', {
        method: 'POST',
        headers: { 'X-Requested-With': 'XMLHttpRequest' },
    })
        .then(function (r) { return r.json(); })
        .then(function (data) {
            var icon = btn.querySelector('#favIcon');
            var text = btn.querySelector('#favText');
            if (data.status === 'favorited') {
                btn.classList.add('favorited');
                if (icon) icon.textContent = '♥';
                if (text) text.textContent = '已收藏';
                showToast('已收藏', 'success');
            } else {
                btn.classList.remove('favorited');
                if (icon) icon.textContent = '♡';
                if (text) text.textContent = '收藏';
                showToast('已取消收藏', 'info');
            }
        })
        .catch(function () {
            showToast('操作失败，请重试', 'danger');
        });
});

/* ── 搜索 Enter ────────────────────────── */
document.addEventListener('DOMContentLoaded', function () {
    var searchInput = document.querySelector('.search-input');
    if (searchInput) {
        searchInput.addEventListener('keydown', function (e) {
            if (e.key === 'Enter') {
                var form = this.closest('form');
                if (form) form.submit();
            }
        });
    }
});
