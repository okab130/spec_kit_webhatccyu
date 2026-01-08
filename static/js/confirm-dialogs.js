/**
 * 確認ダイアログ機能
 */

document.addEventListener('DOMContentLoaded', function() {
    // 削除確認
    const deleteButtons = document.querySelectorAll('[data-confirm-delete]');
    deleteButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const message = this.getAttribute('data-confirm-delete') || '本当に削除しますか？';
            
            if (confirm(message)) {
                const form = this.closest('form');
                if (form) {
                    form.submit();
                } else {
                    window.location.href = this.href;
                }
            }
        });
    });

    // 送信確認
    const submitButtons = document.querySelectorAll('[data-confirm-submit]');
    submitButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            const message = this.getAttribute('data-confirm-submit') || '送信してもよろしいですか？';
            
            if (!confirm(message)) {
                e.preventDefault();
            }
        });
    });

    // 承認確認
    const approveButtons = document.querySelectorAll('[data-confirm-approve]');
    approveButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const message = this.getAttribute('data-confirm-approve') || '承認してもよろしいですか？';
            
            if (confirm(message)) {
                const form = this.closest('form');
                if (form) {
                    form.submit();
                } else {
                    window.location.href = this.href;
                }
            }
        });
    });

    // 却下確認
    const rejectButtons = document.querySelectorAll('[data-confirm-reject]');
    rejectButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const message = this.getAttribute('data-confirm-reject') || '却下してもよろしいですか？';
            
            if (confirm(message)) {
                const form = this.closest('form');
                if (form) {
                    form.submit();
                } else {
                    window.location.href = this.href;
                }
            }
        });
    });
});
