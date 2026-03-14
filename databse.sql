-- Create database
CREATE DATABASE seed_shop;
USE seed_shop;

-- Users table
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password VARCHAR(200) NOT NULL,
    is_admin BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Products table
CREATE TABLE products (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    category ENUM('vegetables', 'fruits', 'flowers', 'herbs') NOT NULL,
    description TEXT,
    price DECIMAL(10,2) NOT NULL,
    germination_rate VARCHAR(50),
    planting_season VARCHAR(100),
    care_instructions TEXT,
    image_url VARCHAR(200),
    stock_quantity INT DEFAULT 0,
    rating DECIMAL(3,2) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Reviews table
CREATE TABLE reviews (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    product_id INT,
    rating INT CHECK (rating >= 1 AND rating <= 5),
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- Orders table
CREATE TABLE orders (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    total_amount DECIMAL(10,2) NOT NULL,
    status ENUM('pending', 'processing', 'shipped', 'delivered', 'cancelled') DEFAULT 'pending',
    payment_method VARCHAR(50),
    shipping_address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Order items table
CREATE TABLE order_items (
    id INT PRIMARY KEY AUTO_INCREMENT,
    order_id INT,
    product_id INT,
    quantity INT NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- Newsletter subscribers
CREATE TABLE newsletter_subscribers (
    id INT PRIMARY KEY AUTO_INCREMENT,
    email VARCHAR(120) UNIQUE NOT NULL,
    subscribed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sample data
INSERT INTO products (name, category, description, price, germination_rate, planting_season, care_instructions, image_url, stock_quantity) VALUES
('Heirloom Tomato Seeds', 'vegetables', 'Organic heirloom tomato seeds producing sweet, juicy fruits. Perfect for salads and sauces.', 4.99, '85-90%', 'Spring (after last frost)', 'Plant 1/4 inch deep in well-draining soil. Water regularly and provide support for vines.', '/images/tomato-seeds.jpg', 150),
('Wild Strawberry Seeds', 'fruits', 'Alpine strawberry seeds that produce small but intensely flavored berries.', 3.99, '80-85%', 'Spring or Fall', 'Sow on soil surface, do not cover. Keep moist until germination.', '/images/strawberry-seeds.jpg', 200),
('Mammoth Sunflower Seeds', 'flowers', 'Giant sunflowers reaching 12 feet tall with massive 12-inch flower heads.', 2.99, '90-95%', 'Spring to early Summer', 'Plant 1 inch deep in full sun. Space 18 inches apart. Stake if necessary.', '/images/sunflower-seeds.jpg', 300),
('Sweet Basil Seeds', 'herbs', 'Classic Italian basil for pesto, salads, and garnishes. Highly aromatic.', 2.49, '88-92%', 'Spring (after frost)', 'Plant 1/4 inch deep in warm soil. Pinch flowers to encourage leaf growth.', '/images/basil-seeds.jpg', 250);