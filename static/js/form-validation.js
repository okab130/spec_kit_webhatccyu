/**
 * フォームバリデーション強化
 * クライアント側のバリデーション処理
 */

document.addEventListener('DOMContentLoaded', function() {
    
    // すべてのフォームにバリデーションを適用
    const forms = document.querySelectorAll('form[data-validate="true"]');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!validateForm(this)) {
                e.preventDefault();
                e.stopPropagation();
                showValidationErrors();
            }
        });
        
        // リアルタイムバリデーション
        const inputs = form.querySelectorAll('input, select, textarea');
        inputs.forEach(input => {
            input.addEventListener('blur', function() {
                validateField(this);
            });
            
            // 入力時にエラーをクリア
            input.addEventListener('input', function() {
                clearFieldError(this);
            });
        });
    });
    
    // 郵便番号の自動フォーマット
    const postalCodeInputs = document.querySelectorAll('input[name*="postal_code"]');
    postalCodeInputs.forEach(input => {
        input.addEventListener('input', function(e) {
            let value = e.target.value.replace(/[^0-9]/g, '');
            if (value.length >= 3) {
                value = value.slice(0, 3) + '-' + value.slice(3, 7);
            }
            e.target.value = value;
        });
    });
    
    // 電話番号の自動フォーマット（オプション）
    const phoneInputs = document.querySelectorAll('input[name*="phone"]');
    phoneInputs.forEach(input => {
        input.addEventListener('blur', function(e) {
            formatPhoneNumber(e.target);
        });
    });
    
    // 金額フィールドの自動計算
    setupAmountCalculation();
    
    // 日付フィールドの制約
    setupDateConstraints();
});

/**
 * フォーム全体のバリデーション
 */
function validateForm(form) {
    let isValid = true;
    const inputs = form.querySelectorAll('input, select, textarea');
    
    inputs.forEach(input => {
        if (!validateField(input)) {
            isValid = false;
        }
    });
    
    return isValid;
}

/**
 * 個別フィールドのバリデーション
 */
function validateField(field) {
    // 非表示フィールドやreadonlyフィールドはスキップ
    if (field.type === 'hidden' || field.readOnly || field.disabled) {
        return true;
    }
    
    let isValid = true;
    let errorMessage = '';
    
    // 必須チェック
    if (field.required && !field.value.trim()) {
        isValid = false;
        errorMessage = 'この項目は必須です。';
    }
    
    // 型別バリデーション
    if (isValid && field.value.trim()) {
        switch (field.type) {
            case 'email':
                if (!validateEmail(field.value)) {
                    isValid = false;
                    errorMessage = 'メールアドレスの形式が正しくありません。';
                }
                break;
            case 'number':
                if (!validateNumber(field)) {
                    isValid = false;
                    errorMessage = '数値を正しく入力してください。';
                }
                break;
            case 'tel':
                if (!validatePhone(field.value)) {
                    isValid = false;
                    errorMessage = '電話番号の形式が正しくありません。';
                }
                break;
            case 'date':
                if (!validateDate(field)) {
                    isValid = false;
                    errorMessage = '日付を正しく入力してください。';
                }
                break;
        }
    }
    
    // カスタムバリデーション（data属性）
    if (isValid && field.dataset.validate) {
        const result = customValidate(field);
        if (!result.valid) {
            isValid = false;
            errorMessage = result.message;
        }
    }
    
    // エラー表示の更新
    if (!isValid) {
        showFieldError(field, errorMessage);
    } else {
        clearFieldError(field);
    }
    
    return isValid;
}

/**
 * メールアドレスのバリデーション
 */
function validateEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

/**
 * 数値のバリデーション
 */
function validateNumber(field) {
    const value = parseFloat(field.value);
    
    if (isNaN(value)) {
        return false;
    }
    
    // min/max チェック
    if (field.min && value < parseFloat(field.min)) {
        return false;
    }
    
    if (field.max && value > parseFloat(field.max)) {
        return false;
    }
    
    return true;
}

/**
 * 電話番号のバリデーション
 */
function validatePhone(phone) {
    // 数字とハイフンのみ、10-11桁
    const cleaned = phone.replace(/[^0-9]/g, '');
    return cleaned.length >= 10 && cleaned.length <= 11;
}

/**
 * 日付のバリデーション
 */
function validateDate(field) {
    if (!field.value) {
        return true;
    }
    
    const date = new Date(field.value);
    if (isNaN(date.getTime())) {
        return false;
    }
    
    // min/max チェック
    if (field.min) {
        const minDate = new Date(field.min);
        if (date < minDate) {
            return false;
        }
    }
    
    if (field.max) {
        const maxDate = new Date(field.max);
        if (date > maxDate) {
            return false;
        }
    }
    
    return true;
}

/**
 * カスタムバリデーション
 */
function customValidate(field) {
    const validateType = field.dataset.validate;
    let result = { valid: true, message: '' };
    
    switch (validateType) {
        case 'postal_code':
            const postalPattern = /^\d{3}-?\d{4}$/;
            if (!postalPattern.test(field.value)) {
                result = {
                    valid: false,
                    message: '郵便番号は「123-4567」の形式で入力してください。'
                };
            }
            break;
        case 'katakana':
            const katakanaPattern = /^[ァ-ヴー\s]+$/;
            if (!katakanaPattern.test(field.value)) {
                result = {
                    valid: false,
                    message: 'カタカナで入力してください。'
                };
            }
            break;
        case 'alphanumeric':
            const alphanumericPattern = /^[a-zA-Z0-9]+$/;
            if (!alphanumericPattern.test(field.value)) {
                result = {
                    valid: false,
                    message: '英数字のみで入力してください。'
                };
            }
            break;
    }
    
    return result;
}

/**
 * フィールドエラーの表示
 */
function showFieldError(field, message) {
    field.classList.add('is-invalid');
    field.classList.remove('is-valid');
    
    // 既存のエラーメッセージを削除
    const existingError = field.parentElement.querySelector('.invalid-feedback.js-error');
    if (existingError) {
        existingError.remove();
    }
    
    // 新しいエラーメッセージを追加
    const errorDiv = document.createElement('div');
    errorDiv.className = 'invalid-feedback d-block js-error';
    errorDiv.innerHTML = `<i class="bi bi-exclamation-circle me-1"></i>${message}`;
    field.parentElement.appendChild(errorDiv);
}

/**
 * フィールドエラーのクリア
 */
function clearFieldError(field) {
    field.classList.remove('is-invalid');
    
    const errorDiv = field.parentElement.querySelector('.invalid-feedback.js-error');
    if (errorDiv) {
        errorDiv.remove();
    }
    
    // 値がある場合はis-validクラスを追加
    if (field.value.trim() && !field.classList.contains('is-invalid')) {
        field.classList.add('is-valid');
    } else {
        field.classList.remove('is-valid');
    }
}

/**
 * バリデーションエラーの一覧表示
 */
function showValidationErrors() {
    const firstError = document.querySelector('.is-invalid');
    if (firstError) {
        firstError.scrollIntoView({ behavior: 'smooth', block: 'center' });
        firstError.focus();
    }
}

/**
 * 電話番号のフォーマット
 */
function formatPhoneNumber(field) {
    let value = field.value.replace(/[^0-9]/g, '');
    
    if (value.length === 10) {
        // 03-1234-5678 形式
        field.value = value.slice(0, 2) + '-' + value.slice(2, 6) + '-' + value.slice(6);
    } else if (value.length === 11) {
        // 090-1234-5678 形式
        field.value = value.slice(0, 3) + '-' + value.slice(3, 7) + '-' + value.slice(7);
    }
}

/**
 * 金額の自動計算設定
 */
function setupAmountCalculation() {
    const tables = document.querySelectorAll('.item-formset');
    
    tables.forEach(table => {
        const rows = table.querySelectorAll('tr[data-form-index]');
        
        rows.forEach(row => {
            const quantityInput = row.querySelector('input[name$="-quantity"]');
            const unitPriceInput = row.querySelector('input[name$="-unit_price"]');
            const amountInput = row.querySelector('input[name$="-amount"]');
            
            if (quantityInput && unitPriceInput && amountInput) {
                [quantityInput, unitPriceInput].forEach(input => {
                    input.addEventListener('input', function() {
                        calculateAmount(quantityInput, unitPriceInput, amountInput);
                    });
                });
            }
        });
    });
}

/**
 * 金額の計算
 */
function calculateAmount(quantityInput, unitPriceInput, amountInput) {
    const quantity = parseFloat(quantityInput.value) || 0;
    const unitPrice = parseFloat(unitPriceInput.value) || 0;
    const amount = quantity * unitPrice;
    
    amountInput.value = Math.round(amount);
    
    // 合計金額の更新
    updateTotalAmount();
}

/**
 * 合計金額の更新
 */
function updateTotalAmount() {
    const amountInputs = document.querySelectorAll('input[name$="-amount"]');
    let total = 0;
    
    amountInputs.forEach(input => {
        if (!input.closest('tr').querySelector('input[name$="-DELETE"]')?.checked) {
            total += parseFloat(input.value) || 0;
        }
    });
    
    const totalDisplay = document.querySelector('#total-amount');
    if (totalDisplay) {
        totalDisplay.textContent = total.toLocaleString('ja-JP');
    }
    
    const subtotalInput = document.querySelector('input[name="subtotal"]');
    if (subtotalInput) {
        subtotalInput.value = total;
    }
}

/**
 * 日付フィールドの制約設定
 */
function setupDateConstraints() {
    const today = new Date().toISOString().split('T')[0];
    
    // 未来の日付のみ許可
    const futureDateInputs = document.querySelectorAll('input[type="date"][data-future="true"]');
    futureDateInputs.forEach(input => {
        if (!input.min) {
            input.min = today;
        }
    });
    
    // 過去の日付のみ許可
    const pastDateInputs = document.querySelectorAll('input[type="date"][data-past="true"]');
    pastDateInputs.forEach(input => {
        if (!input.max) {
            input.max = today;
        }
    });
}

/**
 * パスワード強度チェック
 */
function checkPasswordStrength(password) {
    let strength = 0;
    const feedback = [];
    
    if (password.length >= 8) {
        strength += 1;
    } else {
        feedback.push('8文字以上');
    }
    
    if (/[A-Z]/.test(password)) {
        strength += 1;
    } else {
        feedback.push('英大文字を含む');
    }
    
    if (/[a-z]/.test(password)) {
        strength += 1;
    } else {
        feedback.push('英小文字を含む');
    }
    
    if (/[0-9]/.test(password)) {
        strength += 1;
    } else {
        feedback.push('数字を含む');
    }
    
    return {
        strength: strength,
        feedback: feedback,
        isStrong: strength === 4
    };
}

/**
 * パスワード強度インジケーターの表示
 */
function showPasswordStrength(field) {
    const result = checkPasswordStrength(field.value);
    
    let indicatorDiv = field.parentElement.querySelector('.password-strength');
    if (!indicatorDiv) {
        indicatorDiv = document.createElement('div');
        indicatorDiv.className = 'password-strength mt-2';
        field.parentElement.appendChild(indicatorDiv);
    }
    
    let strengthClass = '';
    let strengthText = '';
    
    switch (result.strength) {
        case 0:
        case 1:
            strengthClass = 'text-danger';
            strengthText = '弱い';
            break;
        case 2:
            strengthClass = 'text-warning';
            strengthText = '普通';
            break;
        case 3:
            strengthClass = 'text-info';
            strengthText = '良い';
            break;
        case 4:
            strengthClass = 'text-success';
            strengthText = '強い';
            break;
    }
    
    let html = `<div class="${strengthClass}"><strong>パスワード強度: ${strengthText}</strong></div>`;
    
    if (result.feedback.length > 0) {
        html += '<div class="text-muted small">必要な要素: ' + result.feedback.join('、') + '</div>';
    }
    
    indicatorDiv.innerHTML = html;
}

// パスワードフィールドに強度チェックを適用
document.addEventListener('DOMContentLoaded', function() {
    const passwordInputs = document.querySelectorAll('input[type="password"][data-check-strength="true"]');
    passwordInputs.forEach(input => {
        input.addEventListener('input', function() {
            showPasswordStrength(this);
        });
    });
});
