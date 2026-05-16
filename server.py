#!/usr/bin/env python3
import json
import os
import uuid
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

PORT = 8080
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
STATIC_DIR = os.path.join(os.path.dirname(__file__), 'static')
TEMPLATES_DIR = os.path.join(os.path.dirname(__file__), 'templates')

MIME_TYPES = {
    '.html': 'text/html; charset=utf-8',
    '.css': 'text/css; charset=utf-8',
    '.js': 'application/javascript; charset=utf-8',
    '.json': 'application/json; charset=utf-8',
    '.png': 'image/png',
    '.jpg': 'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.gif': 'image/gif',
    '.svg': 'image/svg+xml',
    '.ico': 'image/x-icon',
}

def load_json(filename):
    filepath = os.path.join(DATA_DIR, filename)
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_json(filename, data):
    filepath = os.path.join(DATA_DIR, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def generate_id(prefix):
    return f"{prefix}_{uuid.uuid4().hex[:8]}"

class CraftShopHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def send_json_response(self, data, status=200):
        response = json.dumps(data, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', len(response))
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(response)

    def send_static_file(self, filepath, content_type):
        try:
            with open(filepath, 'rb') as f:
                content = f.read()
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', len(content))
            self.end_headers()
            self.wfile.write(content)
        except FileNotFoundError:
            self.send_error(404, 'File Not Found')

    def send_template(self, template_name):
        filepath = os.path.join(TEMPLATES_DIR, template_name)
        if not os.path.exists(filepath):
            filepath = os.path.join(TEMPLATES_DIR, '404.html')
        self.send_static_file(filepath, 'text/html; charset=utf-8')

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path.startswith('/api/'):
            self.handle_api_get(path, parsed)
            return

        if path.startswith('/static/'):
            static_path = os.path.join(STATIC_DIR, path[8:])
            ext = os.path.splitext(static_path)[1].lower()
            content_type = MIME_TYPES.get(ext, 'application/octet-stream')
            self.send_static_file(static_path, content_type)
            return

        if path == '/' or path == '/index.html':
            self.send_template('index.html')
        elif path == '/cart':
            self.send_template('cart.html')
        elif path == '/orders':
            self.send_template('orders.html')
        elif path == '/seller':
            self.send_template('seller-center.html')
        elif path == '/login':
            self.send_template('login.html')
        elif path.startswith('/product/'):
            self.send_template('product.html')
        elif path.startswith('/order/'):
            self.send_template('order-detail.html')
        elif path.startswith('/review/'):
            self.send_template('review.html')
        elif path.startswith('/shop/'):
            self.send_template('shop.html')
        else:
            self.send_template('404.html')

    def handle_api_get(self, path, parsed):
        params = parse_qs(parsed.query)

        if path == '/api/products':
            products = load_json('products.json')
            craft = params.get('craft', [None])[0]
            material = params.get('material', [None])[0]
            min_price = params.get('minPrice', [None])[0]
            max_price = params.get('maxPrice', [None])[0]
            category = params.get('category', [None])[0]

            filtered = []
            for p in products:
                if p.get('status') != 'published':
                    continue
                if craft and p.get('craft') != craft:
                    continue
                if material and p.get('material') != material:
                    continue
                if min_price and p.get('price', 0) < int(min_price):
                    continue
                if max_price and p.get('price', 0) > int(max_price):
                    continue
                if category and p.get('category') != category:
                    continue
                filtered.append(p)

            self.send_json_response({'success': True, 'products': filtered})

        elif path == '/api/products/hot':
            products = load_json('products.json')
            published = [p for p in products if p.get('status') == 'published']
            published.sort(key=lambda x: x.get('sales', 0), reverse=True)
            self.send_json_response({'success': True, 'products': published[:6]})

        elif path.startswith('/api/products/'):
            product_id = path.split('/')[-1]
            products = load_json('products.json')
            product = next((p for p in products if p['id'] == product_id), None)
            if product:
                self.send_json_response({'success': True, 'product': product})
            else:
                self.send_json_response({'success': False, 'error': 'Product not found'}, 404)

        elif path == '/api/shops':
            shops = load_json('shops.json')
            for shop in shops:
                total_rating = shop.get('totalRating', 0)
                review_count = shop.get('reviewCount', 1)
                shop['rating'] = total_rating / review_count if review_count > 0 else 0
            self.send_json_response({'success': True, 'shops': shops})

        elif path.startswith('/api/shops/'):
            shop_id = path.split('/')[-1]
            if shop_id.endswith('/follow-status'):
                shop_id = shop_id.replace('/follow-status', '')
                follows = load_json('follows.json')
                following = any(f.get('shopId') == shop_id for f in follows)
                self.send_json_response({'success': True, 'following': following})
                return
            shops = load_json('shops.json')
            shop = next((s for s in shops if s['id'] == shop_id), None)
            if shop:
                total_rating = shop.get('totalRating', 0)
                review_count = shop.get('reviewCount', 1)
                shop['rating'] = total_rating / review_count if review_count > 0 else 0
                products = load_json('products.json')
                shop_products = [p for p in products if p.get('shopId') == shop_id and p.get('status') == 'published']
                self.send_json_response({'success': True, 'shop': shop, 'products': shop_products})
            else:
                self.send_json_response({'success': False, 'error': 'Shop not found'}, 404)

        elif path == '/api/cart':
            cart = load_json('cart.json')
            products = load_json('products.json')
            for item in cart:
                item['product'] = next((p for p in products if p['id'] == item['productId']), None)
            self.send_json_response({'success': True, 'items': cart})

        elif path == '/api/orders':
            orders = load_json('orders.json')
            status = params.get('status', [None])[0]
            if status:
                orders = [o for o in orders if o.get('status') == status]
            self.send_json_response({'success': True, 'orders': orders})

        elif path.startswith('/api/orders/'):
            order_id = path.split('/')[-1]
            orders = load_json('orders.json')
            order = next((o for o in orders if o['id'] == order_id), None)
            if order:
                products = load_json('products.json')
                for item in order.get('items', []):
                    item['product'] = next((p for p in products if p['id'] == item['productId']), None)
                self.send_json_response({'success': True, 'order': order})
            else:
                self.send_json_response({'success': False, 'error': 'Order not found'}, 404)

        elif path == '/api/reviews':
            product_id = params.get('productId', [None])[0]
            reviews = load_json('reviews.json')
            if product_id:
                reviews = [r for r in reviews if r.get('productId') == product_id]
            self.send_json_response({'success': True, 'reviews': reviews})

        elif path == '/api/user':
            users = load_json('users.json')
            user = users[0] if users else None
            self.send_json_response({'success': True, 'user': user})

        else:
            self.send_json_response({'success': False, 'error': 'Not found'}, 404)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path.startswith('/api/'):
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length).decode('utf-8')
            data = json.loads(body) if body else {}
            self.handle_api_post(path, data)

    def handle_api_post(self, path, data):
        if path == '/api/login':
            users = load_json('users.json')
            user = next((u for u in users if u.get('username') == data.get('username')), None)
            if user and user.get('password') == data.get('password'):
                self.send_json_response({'success': True, 'user': user, 'token': 'demo_token'})
            else:
                self.send_json_response({'success': False, 'error': 'Invalid credentials'}, 401)

        elif path == '/api/register':
            users = load_json('users.json')
            new_user = {
                'id': generate_id('user'),
                'username': data.get('username'),
                'email': data.get('email'),
                'password': data.get('password'),
                'role': data.get('role', 'buyer'),
                'createdAt': os.popen('date -u +%Y-%m-%dT%H:%M:%SZ').read().strip()
            }
            users.append(new_user)
            save_json('users.json', users)
            self.send_json_response({'success': True, 'user': new_user})

        elif path == '/api/products':
            products = load_json('products.json')
            new_product = {
                'id': generate_id('prod'),
                'shopId': data.get('shopId', 'shop_001'),
                'title': data.get('title'),
                'description': data.get('description'),
                'price': data.get('price'),
                'stock': data.get('stock'),
                'craft': data.get('craft'),
                'material': data.get('material'),
                'images': data.get('images', []),
                'category': data.get('category'),
                'customizable': data.get('customizable', False),
                'status': data.get('status', 'draft'),
                'sales': 0,
                'createdAt': os.popen('date -u +%Y-%m-%dT%H:%M:%SZ').read().strip()
            }
            products.append(new_product)
            save_json('products.json', products)
            self.send_json_response({'success': True, 'product': new_product})

        elif path == '/api/cart':
            cart = load_json('cart.json')
            new_item = {
                'id': generate_id('cart'),
                'userId': data.get('userId', 'user_003'),
                'productId': data.get('productId'),
                'quantity': data.get('quantity', 1),
                'customRequest': data.get('customRequest', ''),
                'addedAt': os.popen('date -u +%Y-%m-%dT%H:%M:%SZ').read().strip()
            }
            cart.append(new_item)
            save_json('cart.json', cart)
            self.send_json_response({'success': True, 'item': new_item})

        elif path == '/api/checkout':
            cart = load_json('cart.json')
            orders = load_json('orders.json')
            products = load_json('products.json')

            new_orders = []
            for item in cart:
                product = next((p for p in products if p['id'] == item['productId']), None)
                if product:
                    is_custom = product.get('customizable') and item.get('customRequest')
                    status = 'pending_confirmation' if is_custom else 'producing'

                    latest_price = product['price']
                    total_amount = latest_price * item['quantity']

                    order = {
                        'id': generate_id('order'),
                        'orderNo': os.popen('date +%Y%m%d%H%M%S').read().strip(),
                        'buyerId': item.get('userId', 'user_003'),
                        'shopId': product.get('shopId'),
                        'items': [{
                            'productId': item['productId'],
                            'product': None,
                            'quantity': item['quantity'],
                            'price': latest_price,
                            'customRequest': item.get('customRequest', '')
                        }],
                        'totalAmount': total_amount,
                        'status': status,
                        'customRequest': item.get('customRequest', ''),
                        'createdAt': os.popen('date -u +%Y-%m-%dT%H:%M:%SZ').read().strip(),
                        'updatedAt': os.popen('date -u +%Y-%m-%dT%H:%M:%SZ').read().strip()
                    }
                    orders.append(order)
                    new_orders.append(order)

            save_json('orders.json', orders)
            save_json('cart.json', [])
            self.send_json_response({'success': True, 'orders': new_orders})

        elif path.startswith('/api/orders/') and path.endswith('/confirm'):
            order_id = path.split('/')[-2]
            orders = load_json('orders.json')
            products = load_json('products.json')
            success = False
            for order in orders:
                if order['id'] == order_id:
                    for item in order.get('items', []):
                        product = next((p for p in products if p['id'] == item['productId']), None)
                        if product:
                            if product['stock'] >= item['quantity']:
                                product['stock'] -= item['quantity']
                                product['sales'] += item['quantity']
                                success = True
                            else:
                                success = False
                                break
                    if success:
                        order['status'] = 'producing'
                        order['updatedAt'] = os.popen('date -u +%Y-%m-%dT%H:%M:%SZ').read().strip()
                    break

            if success:
                save_json('orders.json', orders)
                save_json('products.json', products)
                self.send_json_response({'success': True, 'order': order})
            else:
                self.send_json_response({'success': False, 'error': '库存不足'}, 400)

        elif path.startswith('/api/orders/') and path.endswith('/reject'):
            order_id = path.split('/')[-2]
            orders = load_json('orders.json')
            for order in orders:
                if order['id'] == order_id:
                    order['status'] = 'rejected'
                    order['updatedAt'] = os.popen('date -u +%Y-%m-%dT%H:%M:%SZ').read().strip()
                    break
            save_json('orders.json', orders)
            self.send_json_response({'success': True, 'order': order})

        elif path.startswith('/api/orders/') and path.endswith('/ship'):
            order_id = path.split('/')[-2]
            orders = load_json('orders.json')
            for order in orders:
                if order['id'] == order_id:
                    order['status'] = 'shipped'
                    order['trackingNumber'] = data.get('trackingNumber', '')
                    order['updatedAt'] = os.popen('date -u +%Y-%m-%dT%H:%M:%SZ').read().strip()
                    break
            save_json('orders.json', orders)
            self.send_json_response({'success': True, 'order': order})

        elif path.startswith('/api/orders/') and path.endswith('/receive'):
            order_id = path.split('/')[-2]
            orders = load_json('orders.json')
            for order in orders:
                if order['id'] == order_id:
                    order['status'] = 'received'
                    order['updatedAt'] = os.popen('date -u +%Y-%m-%dT%H:%M:%SZ').read().strip()
                    break
            save_json('orders.json', orders)
            self.send_json_response({'success': True, 'order': order})

        elif path == '/api/reviews':
            reviews = load_json('reviews.json')
            shops = load_json('shops.json')
            new_review = {
                'id': generate_id('review'),
                'orderId': data.get('orderId'),
                'productId': data.get('productId'),
                'userId': data.get('userId', 'user_003'),
                'shopId': data.get('shopId', 'shop_001'),
                'content': data.get('content'),
                'images': data.get('images', []),
                'rating': data.get('rating', 5),
                'createdAt': os.popen('date -u +%Y-%m-%dT%H:%M:%SZ').read().strip()
            }
            reviews.append(new_review)
            for shop in shops:
                if shop['id'] == new_review['shopId']:
                    shop['totalRating'] = shop.get('totalRating', 0) + new_review['rating']
                    shop['reviewCount'] = shop.get('reviewCount', 0) + 1
                    break
            save_json('reviews.json', reviews)
            save_json('shops.json', shops)
            self.send_json_response({'success': True, 'review': new_review})

        elif path.startswith('/api/reviews/') and path.endswith('/reply'):
            review_id = path.split('/')[-2]
            reviews = load_json('reviews.json')
            for review in reviews:
                if review['id'] == review_id:
                    review['reply'] = data.get('reply', '')
                    break
            save_json('reviews.json', reviews)
            self.send_json_response({'success': True, 'review': review})

        elif path.startswith('/api/shops/') and path.endswith('/follow'):
            shop_id = path.split('/')[-2]
            follows = load_json('follows.json')
            existing = next((f for f in follows if f.get('shopId') == shop_id), None)
            if existing:
                follows.remove(existing)
                following = False
            else:
                follows.append({
                    'id': generate_id('follow'),
                    'userId': 'user_003',
                    'shopId': shop_id,
                    'createdAt': os.popen('date -u +%Y-%m-%dT%H:%M:%SZ').read().strip()
                })
                following = True
            save_json('follows.json', follows)
            self.send_json_response({'success': True, 'following': following})

        else:
            self.send_json_response({'success': False, 'error': 'Not found'}, 404)

    def do_PUT(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path.startswith('/api/'):
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length).decode('utf-8')
            data = json.loads(body) if body else {}

            if path.startswith('/api/products/'):
                product_id = path.split('/')[-1]
                products = load_json('products.json')
                for product in products:
                    if product['id'] == product_id:
                        product.update(data)
                        break
                save_json('products.json', products)
                self.send_json_response({'success': True, 'product': product})
            elif path.startswith('/api/cart/'):
                item_id = path.split('/')[-1]
                cart = load_json('cart.json')
                for item in cart:
                    if item['id'] == item_id:
                        item['quantity'] = data.get('quantity', item['quantity'])
                        break
                save_json('cart.json', cart)
                self.send_json_response({'success': True})
            else:
                self.send_json_response({'success': False, 'error': 'Not found'}, 404)

    def do_DELETE(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path.startswith('/api/cart/'):
            item_id = path.split('/')[-1]
            cart = load_json('cart.json')
            cart = [item for item in cart if item['id'] != item_id]
            save_json('cart.json', cart)
            self.send_json_response({'success': True})

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

if __name__ == '__main__':
    server = HTTPServer(('localhost', PORT), CraftShopHandler)
    print(f"Server running at http://localhost:{PORT}")
    print("Press Ctrl+C to stop the server")
    server.serve_forever()
