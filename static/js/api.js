const API = {
    baseUrl: '/api',

    async request(endpoint, options = {}) {
        const url = this.baseUrl + endpoint;
        const defaultOptions = {
            headers: {
                'Content-Type': 'application/json',
            },
        };
        const finalOptions = { ...defaultOptions, ...options };
        if (finalOptions.body && typeof finalOptions.body !== 'string') {
            finalOptions.body = JSON.stringify(finalOptions.body);
        }
        const response = await fetch(url, finalOptions);
        return response.json();
    },

    getProducts(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/products${query ? '?' + query : ''}`);
    },

    getHotProducts() {
        return this.request('/products/hot');
    },

    getProduct(id) {
        return this.request(`/products/${id}`);
    },

    getCart() {
        return this.request('/cart');
    },

    addToCart(data) {
        return this.request('/cart', {
            method: 'POST',
            body: data,
        });
    },

    updateCartItem(itemId, quantity) {
        return this.request(`/cart/${itemId}`, {
            method: 'PUT',
            body: { quantity },
        });
    },

    removeFromCart(itemId) {
        return this.request(`/cart/${itemId}`, {
            method: 'DELETE',
        });
    },

    checkout() {
        return this.request('/checkout', {
            method: 'POST',
        });
    },

    getOrders(status) {
        const params = status ? { status } : {};
        const query = new URLSearchParams(params).toString();
        return this.request(`/orders${query ? '?' + query : ''}`);
    },

    getOrder(id) {
        return this.request(`/orders/${id}`);
    },

    confirmOrder(id) {
        return this.request(`/orders/${id}/confirm`, {
            method: 'POST',
        });
    },

    rejectOrder(id) {
        return this.request(`/orders/${id}/reject`, {
            method: 'POST',
        });
    },

    shipOrder(id, trackingNumber) {
        return this.request(`/orders/${id}/ship`, {
            method: 'POST',
            body: { trackingNumber },
        });
    },

    receiveOrder(id) {
        return this.request(`/orders/${id}/receive`, {
            method: 'POST',
        });
    },

    createReview(data) {
        return this.request('/reviews', {
            method: 'POST',
            body: data,
        });
    },

    getReviews(productId) {
        const params = productId ? { productId } : {};
        const query = new URLSearchParams(params).toString();
        return this.request(`/reviews${query ? '?' + query : ''}`);
    },

    replyReview(id, reply) {
        return this.request(`/reviews/${id}/reply`, {
            method: 'POST',
            body: { reply },
        });
    },

    getShop(shopId) {
        return this.request(`/shops/${shopId}`);
    },

    followShop(shopId) {
        return this.request(`/shops/${shopId}/follow`, {
            method: 'POST',
        });
    },

    login(data) {
        return this.request('/login', {
            method: 'POST',
            body: data,
        });
    },

    register(data) {
        return this.request('/register', {
            method: 'POST',
            body: data,
        });
    },

    createProduct(data) {
        return this.request('/products', {
            method: 'POST',
            body: data,
        });
    },
};
