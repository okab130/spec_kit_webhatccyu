/**
 * ローディング表示機能
 */

document.addEventListener('DOMContentLoaded', function() {
    // ローディングオーバーレイを作成
    const loadingOverlay = document.createElement('div');
    loadingOverlay.id = 'loading-overlay';
    loadingOverlay.className = 'loading-overlay';
    loadingOverlay.innerHTML = `
        <div class="loading-spinner">
            <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">読み込み中...</span>
            </div>
            <div class="loading-text mt-3">処理中です。しばらくお待ちください...</div>
        </div>
    `;
    document.body.appendChild(loadingOverlay);

    // フォーム送信時にローディング表示
    const forms = document.querySelectorAll('form[data-loading]');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            // バリデーションエラーがない場合のみローディング表示
            if (form.checkValidity()) {
                showLoading();
            }
        });
    });

    // ファイルアップロード時にローディング表示
    const fileInputs = document.querySelectorAll('input[type="file"][data-loading]');
    fileInputs.forEach(input => {
        input.addEventListener('change', function() {
            if (this.files.length > 0) {
                showLoading();
                // フォーム送信時にローディングが表示されるため、ここでは自動送信しない
            }
        });
    });

    // リンククリック時にローディング表示（特定のクラスを持つものだけ）
    const loadingLinks = document.querySelectorAll('a[data-loading]');
    loadingLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            // 新規タブで開く場合はローディング表示しない
            if (!e.ctrlKey && !e.metaKey && this.target !== '_blank') {
                showLoading();
            }
        });
    });

    // ページ読み込み完了時にローディング非表示
    window.addEventListener('load', function() {
        hideLoading();
    });

    // 戻るボタンでページに戻った時にローディング非表示
    window.addEventListener('pageshow', function(event) {
        if (event.persisted) {
            hideLoading();
        }
    });
});

/**
 * ローディング表示
 */
function showLoading() {
    const overlay = document.getElementById('loading-overlay');
    if (overlay) {
        overlay.style.display = 'flex';
    }
}

/**
 * ローディング非表示
 */
function hideLoading() {
    const overlay = document.getElementById('loading-overlay');
    if (overlay) {
        overlay.style.display = 'none';
    }
}

/**
 * グローバルに使えるように公開
 */
window.showLoading = showLoading;
window.hideLoading = hideLoading;
