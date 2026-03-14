// cart.js
class ShoppingCart {
    constructor() {
        this.items = [];
        this.loadCart();
    }

    loadCart() {
        const savedCart = localStorage.getItem('cart');
        if (savedCart) {
            this.items = JSON.parse(savedCart);
        }
        this.updateCartDisplay();
    }

    addItem(productId, name, price, quantity = 1) {
        const existingItem = this.items.find(item => item.id === productId);
        
        if (existingItem) {
            existingItem.quantity += quantity;
        } else {
            this.items.push({
                id: productId,
                name: name,
                price: price,
                quantity: quantity
            });
        }
        
        this.saveCart();
        this.updateCartDisplay();
        this.showNotification('Item added to cart!');
    }

    removeItem(productId) {
        this.items = this.items.filter(item => item.id !== productId);
        this.saveCart();
        this.updateCartDisplay();
    }

    updateQuantity(productId, quantity) {
        const item = this.items.find(item => item.id === productId);
        if (item) {
            item.quantity = quantity;
            if (item.quantity <= 0) {
                this.removeItem(productId);
            } else {
                this.saveCart();
                this.updateCartDisplay();
            }
        }
    }

    getTotal() {
        return this.items.reduce((total, item) => total + (item.price * item.quantity), 0);
    }

    getItemCount() {
        return this.items.reduce((count, item) => count + item.quantity, 0);
    }

    saveCart() {
        localStorage.setItem('cart', JSON.stringify(this.items));
        // Update cart count in navbar
        document.querySelector('.cart-count').textContent = this.getItemCount();
    }

    updateCartDisplay() {
        // Update cart modal or dropdown if visible
        const cartContainer = document.getElementById('cart-items');
        if (cartContainer) {
            if (this.items.length === 0) {
                cartContainer.innerHTML = '<p class="empty-cart">Your cart is empty</p>';
            } else {
                cartContainer.innerHTML = this.items.map(item => `
                    <div class="cart-item">
                        <span class="item-name">${item.name}</span>
                        <span class="item-price">$${item.price.toFixed(2)}</span>
                        <input type="number" min="1" value="${item.quantity}" 
                               onchange="cart.updateQuantity('${item.id}', this.value)">
                        <span class="item-total">$${(item.price * item.quantity).toFixed(2)}</span>
                        <button onclick="cart.removeItem('${item.id}')">Remove</button>
                    </div>
                `).join('');
                
                cartContainer.innerHTML += `
                    <div class="cart-total">
                        <strong>Total: $${this.getTotal().toFixed(2)}</strong>
                        <button onclick="checkout()" class="checkout-btn">Proceed to Checkout</button>
                    </div>
                `;
            }
        }
    }

    showNotification(message) {
        const notification = document.createElement('div');
        notification.className = 'notification';
        notification.textContent = message;
        document.body.appendChild(notification);
        
        setTimeout(() => {
            notification.remove();
        }, 3000);
    }

    async checkout() {
        try {
            const response = await fetch('/checkout', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ items: this.items })
            });
            
            const data = await response.json();
            
            if (data.clientSecret) {
                // Redirect to Stripe checkout
                window.location.href = `/checkout/${data.order_id}`;
            }
        } catch (error) {
            console.error('Checkout error:', error);
            alert('There was an error processing your checkout. Please try again.');
        }
    }
}

// Initialize cart
const cart = new ShoppingCart();

// Add to cart buttons
document.querySelectorAll('.add-to-cart').forEach(button => {
    button.addEventListener('click', () => {
        const productId = button.dataset.productId;
        const productName = button.dataset.productName;
        const productPrice = parseFloat(button.dataset.productPrice);
        
        cart.addItem(productId, productName, productPrice);
    });
});