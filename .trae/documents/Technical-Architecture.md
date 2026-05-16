# 在线手工艺品展售平台 - 技术架构文档

## 1. 架构设计

```mermaid
graph TD
    subgraph "前端层 (Frontend)"
        A["HTML 页面"] --> B["CSS 样式"]
        A --> C["JavaScript 交互"]
        B --> D["响应式布局"]
        C --> E["AJAX 请求"]
    end
    
    subgraph "后端层 (Backend - Python Standard Library)"
        F["http.server 服务"] --> G["请求路由处理器"]
        G --> H["API 接口控制器"]
        H --> I["业务逻辑层"]
        I --> J["数据持久化"]
    end
    
    subgraph "数据层 (Data)"
        K["JSON 文件数据库"]
    end
    
    E --> F
    J --> K
```

## 2. 技术选型说明

- **前端**: 原生 HTML5 + CSS3 + JavaScript (ES6+)
  - 不使用任何框架，纯原生实现
  - CSS 使用 Flexbox/Grid 布局
  - JavaScript 使用 Fetch API 进行 AJAX 请求
  - LocalStorage 存储购物车和用户会话

- **后端**: Python 3 标准库
  - `http.server` 作为 HTTP 服务器
  - `json` 处理数据序列化
  - `urllib.parse` 解析请求参数
  - `os` 文件操作
  - 不安装任何第三方包

- **数据库**: JSON 文件存储
  - 所有数据以 JSON 格式存储在文件中
  - 内存缓存优化读取性能

## 3. 目录结构

```
project/
├── server.py              # Python 服务器主文件
├── data/                  # 数据存储目录
│   ├── users.json         # 用户数据
│   ├── products.json      # 商品数据
│   ├── orders.json        # 订单数据
│   ├── reviews.json       # 评价数据
│   ├── shops.json         # 店铺数据
│   └── follows.json       # 关注数据
├── static/                # 静态文件目录
│   ├── css/
│   │   └── style.css      # 主样式文件
│   ├── js/
│   │   ├── app.js         # 主应用脚本
│   │   ├── api.js         # API 封装
│   │   └── utils.js       # 工具函数
│   └── images/            # 图片资源
└── templates/             # HTML 模板
    ├── index.html         # 首页/发现页
    ├── product.html       # 商品详情页
    ├── cart.html          # 购物车页
    ├── orders.html        # 订单列表页
    ├── order-detail.html  # 订单详情页
    ├── review.html        # 评价页
    ├── shop.html          # 店铺主页
    ├── seller-center.html # 卖家中心
    ├── login.html         # 登录注册页
    └── 404.html           # 404页面
```

## 4. 路由定义

| 路由 | 方法 | 用途 |
|------|------|------|
| / | GET | 首页/发现页 |
| /product/{id} | GET | 商品详情页 |
| /cart | GET | 购物车页 |
| /orders | GET | 订单列表页 |
| /order/{id} | GET | 订单详情页 |
| /review/{orderId} | GET | 评价页 |
| /shop/{shopId} | GET | 店铺主页 |
| /seller | GET | 卖家中心 |
| /login | GET | 登录注册页 |

## 5. API 接口定义

### 5.1 用户相关
```typescript
// 用户登录
POST /api/login
Request: { username: string, password: string }
Response: { success: boolean, user: User, token: string }

// 用户注册
POST /api/register
Request: { username: string, password: string, email: string, role: 'buyer'|'seller' }
Response: { success: boolean, user: User }

// 获取当前用户
GET /api/user
Response: { success: boolean, user: User }
```

### 5.2 商品相关
```typescript
// 获取商品列表
GET /api/products?craft=&material=&minPrice=&maxPrice=&category=
Response: { success: boolean, products: Product[] }

// 获取热门商品
GET /api/products/hot
Response: { success: boolean, products: Product[] }

// 获取商品详情
GET /api/products/{id}
Response: { success: boolean, product: Product }

// 创建商品（卖家）
POST /api/products
Request: {
  title: string,
  description: string,
  price: number,
  stock: number,
  craft: string,
  material: string,
  images: string[],
  category: string,
  customizable: boolean,
  status: 'draft'|'published'
}
Response: { success: boolean, product: Product }

// 更新商品（卖家）
PUT /api/products/{id}
Request: Partial<Product>
Response: { success: boolean, product: Product }
```

### 5.3 购物车相关
```typescript
// 获取购物车
GET /api/cart
Response: { success: boolean, items: CartItem[] }

// 添加到购物车
POST /api/cart
Request: { productId: string, quantity: number, customRequest?: string }
Response: { success: boolean, item: CartItem }

// 更新购物车
PUT /api/cart/{itemId}
Request: { quantity: number }
Response: { success: boolean }

// 删除购物车项
DELETE /api/cart/{itemId}
Response: { success: boolean }

// 结算
POST /api/checkout
Response: { success: boolean, orders: Order[] }
```

### 5.4 订单相关
```typescript
// 获取订单列表
GET /api/orders?status=
Response: { success: boolean, orders: Order[] }

// 获取订单详情
GET /api/orders/{id}
Response: { success: boolean, order: Order }

// 确认定制订单（卖家）
POST /api/orders/{id}/confirm
Response: { success: boolean, order: Order }

// 发货（卖家）
POST /api/orders/{id}/ship
Request: { trackingNumber: string }
Response: { success: boolean, order: Order }

// 确认收货（买家）
POST /api/orders/{id}/receive
Response: { success: boolean, order: Order }
```

### 5.5 评价相关
```typescript
// 创建评价
POST /api/reviews
Request: { orderId: string, content: string, images: string[], rating: number }
Response: { success: boolean, review: Review }

// 获取商品评价
GET /api/reviews?productId=
Response: { success: boolean, reviews: Review[] }

// 回复评价（卖家）
POST /api/reviews/{id}/reply
Request: { reply: string }
Response: { success: boolean, review: Review }
```

### 5.6 店铺相关
```typescript
// 获取店铺信息
GET /api/shops/{shopId}
Response: { success: boolean, shop: Shop, products: Product[] }

// 关注/取消关注店铺
POST /api/shops/{shopId}/follow
Response: { success: boolean, following: boolean }

// 获取关注状态
GET /api/shops/{shopId}/follow-status
Response: { success: boolean, following: boolean }
```

## 6. 数据模型

### 6.1 ER 图
```mermaid
erDiagram
    USER ||--o| SHOP : owns
    USER ||--o{ ORDER : places
    USER ||--o{ REVIEW : writes
    USER ||--o{ FOLLOW : follows
    SHOP ||--o{ PRODUCT : sells
    SHOP ||--o{ FOLLOW : followed_by
    PRODUCT ||--o{ CART_ITEM : added_to
    PRODUCT ||--o{ ORDER_ITEM : included_in
    PRODUCT ||--o{ REVIEW : reviewed_by
    ORDER ||--o{ ORDER_ITEM : contains
    ORDER ||--o| REVIEW : has
```

### 6.2 数据结构定义

```typescript
interface User {
  id: string;
  username: string;
  email: string;
  password: string;
  role: 'buyer' | 'seller';
  avatar?: string;
  createdAt: string;
}

interface Shop {
  id: string;
  sellerId: string;
  name: string;
  description: string;
  avatar: string;
  coverImage: string;
  rating: number;
  reviewCount: number;
  createdAt: string;
}

interface Product {
  id: string;
  shopId: string;
  title: string;
  description: string;
  price: number;
  stock: number;
  craft: string;
  material: string;
  images: string[];
  category: string;
  customizable: boolean;
  status: 'draft' | 'published';
  sales: number;
  createdAt: string;
}

interface CartItem {
  id: string;
  userId: string;
  productId: string;
  product: Product;
  quantity: number;
  customRequest?: string;
  addedAt: string;
}

interface Order {
  id: string;
  orderNo: string;
  buyerId: string;
  shopId: string;
  items: OrderItem[];
  totalAmount: number;
  status: 'pending_confirmation' | 'producing' | 'shipped' | 'received' | 'reviewed';
  customRequest?: string;
  trackingNumber?: string;
  createdAt: string;
  updatedAt: string;
}

interface OrderItem {
  productId: string;
  product: Product;
  quantity: number;
  price: number;
  customRequest?: string;
}

interface Review {
  id: string;
  orderId: string;
  productId: string;
  userId: string;
  shopId: string;
  content: string;
  images: string[];
  rating: number;
  reply?: string;
  createdAt: string;
}

interface Follow {
  id: string;
  userId: string;
  shopId: string;
  createdAt: string;
}
```

## 7. 服务器架构

```mermaid
graph TD
    A["HTTP 请求"] --> B["http.server.HTTPServer"]
    B --> C["RequestHandler.handle_request"]
    C --> D{"路由分发"}
    D -->|静态文件| E["serve_static_file"]
    D -->|HTML页面| F["serve_template"]
    D -->|API请求| G["handle_api_request"]
    G --> H{"API路由"}
    H -->|/api/users| I["UserController"]
    H -->|/api/products| J["ProductController"]
    H -->|/api/cart| K["CartController"]
    H -->|/api/orders| L["OrderController"]
    H -->|/api/reviews| M["ReviewController"]
    H -->|/api/shops| N["ShopController"]
    I --> O["JSON 数据文件"]
    J --> O
    K --> O
    L --> O
    M --> O
    N --> O
```

## 8. 启动说明

- 启动命令：`python server.py`
- 访问地址：`http://localhost:8080`
