const Utils = {
    formatPrice(price) {
        return '¥' + (price / 100).toFixed(2);
    },

    formatDate(dateString) {
        const date = new Date(dateString);
        return date.toLocaleDateString('zh-CN', {
            year: 'numeric',
            month: '2-digit',
            day: '2-digit',
        });
    },

    showToast(message, isError = false) {
        const toast = document.createElement('div');
        toast.className = 'toast' + (isError ? ' error' : '');
        toast.textContent = message;
        document.body.appendChild(toast);
        setTimeout(() => toast.classList.add('show'), 10);
        setTimeout(() => {
            toast.classList.remove('show');
            setTimeout(() => toast.remove(), 300);
        }, 3000);
    },

    getStatusText(status) {
        const statusMap = {
            'pending_confirmation': '待确认',
            'producing': '制作中',
            'shipped': '已发货',
            'received': '已收货',
            'reviewed': '已评价',
            'rejected': '已拒绝',
        };
        return statusMap[status] || status;
    },

    getStatusClass(status) {
        const classMap = {
            'pending_confirmation': 'status-pending',
            'producing': 'status-producing',
            'shipped': 'status-shipped',
            'received': 'status-received',
            'reviewed': 'status-reviewed',
            'rejected': 'status-rejected',
        };
        return classMap[status] || '';
    },

    renderStars(rating) {
        let stars = '';
        for (let i = 1; i <= 5; i++) {
            stars += i <= rating ? '★' : '☆';
        }
        return stars;
    },

    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },
};
