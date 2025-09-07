// Sales management JavaScript
class SalesManager {
    constructor() {
        this.currentSale = {
            items: [],
            total: 0
        };
        this.selectedProduct = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.updateDisplay();
    }

    bindEvents() {
        // Product search
        const searchInput = document.getElementById('productSearch');
        searchInput.addEventListener('input', this.debounce(() => {
            this.searchProducts(searchInput.value);
        }, 300));

        // Add product button
        document.getElementById('addProductBtn').addEventListener('click', () => {
            this.addProductToSale();
        });

        // Clear sale button
        document.getElementById('clearSaleBtn').addEventListener('click', () => {
            this.clearSale();
        });

        // Finalize sale button
        document.getElementById('finalizeSaleBtn').addEventListener('click', () => {
            this.finalizeSale();
        });

        // Enter key on search
        searchInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') {
                e.preventDefault();
                this.addProductToSale();
            }
        });
    }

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
    }

    async searchProducts(query) {
        if (query.length < 2) {
            this.hideProductResults();
            return;
        }

        try {
            const response = await fetch(`/api/search_product?q=${encodeURIComponent(query)}`);
            const products = await response.json();
            this.showProductResults(products);
        } catch (error) {
            console.error('Error searching products:', error);
            this.showAlert('Erro ao buscar produtos', 'error');
        }
    }

    showProductResults(products) {
        const resultsDiv = document.getElementById('productResults');
        
        if (products.length === 0) {
            resultsDiv.innerHTML = '<div class="list-group-item text-muted">Nenhum produto encontrado</div>';
            resultsDiv.style.display = 'block';
            this.selectedProduct = null;
            this.updateAddButton();
            return;
        }

        resultsDiv.innerHTML = products.map(product => `
            <div class="list-group-item list-group-item-action product-search-result" 
                 data-product='${JSON.stringify(product)}'>
                <div class="d-flex justify-content-between">
                    <div>
                        <strong>${product.name}</strong><br>
                        <small class="text-muted">Código: ${product.internal_code}</small>
                    </div>
                    <div class="text-end">
                        <strong>R$ ${product.price.toFixed(2)}</strong><br>
                        <small class="text-muted">Estoque: ${product.stock_quantity}</small>
                    </div>
                </div>
            </div>
        `).join('');

        // Bind click events to results
        resultsDiv.querySelectorAll('.product-search-result').forEach(item => {
            item.addEventListener('click', () => {
                this.selectProduct(JSON.parse(item.getAttribute('data-product')));
            });
        });

        resultsDiv.style.display = 'block';
    }

    hideProductResults() {
        document.getElementById('productResults').style.display = 'none';
        this.selectedProduct = null;
        this.updateAddButton();
    }

    selectProduct(product) {
        this.selectedProduct = product;
        
        // Highlight selected product
        document.querySelectorAll('.product-search-result').forEach(item => {
            item.classList.remove('selected');
        });
        
        event.target.closest('.product-search-result').classList.add('selected');
        
        // Update search input
        document.getElementById('productSearch').value = `${product.internal_code} - ${product.name}`;
        
        this.updateAddButton();
    }

    updateAddButton() {
        const addBtn = document.getElementById('addProductBtn');
        addBtn.disabled = !this.selectedProduct;
    }

    addProductToSale() {
        if (!this.selectedProduct) {
            this.showAlert('Selecione um produto primeiro', 'warning');
            return;
        }

        // Check if product already exists in sale
        const existingItem = this.currentSale.items.find(item => 
            item.product_id === this.selectedProduct.id
        );

        if (existingItem) {
            if (existingItem.quantity < this.selectedProduct.stock_quantity) {
                existingItem.quantity += 1;
                existingItem.subtotal = existingItem.quantity * existingItem.unit_price;
            } else {
                this.showAlert('Quantidade em estoque insuficiente', 'warning');
                return;
            }
        } else {
            this.currentSale.items.push({
                product_id: this.selectedProduct.id,
                name: this.selectedProduct.name,
                internal_code: this.selectedProduct.internal_code,
                unit_price: this.selectedProduct.price,
                quantity: 1,
                subtotal: this.selectedProduct.price,
                max_quantity: this.selectedProduct.stock_quantity
            });
        }

        this.updateDisplay();
        this.clearSearch();
        this.showAlert('Produto adicionado à venda', 'success');
    }

    removeItemFromSale(index) {
        this.currentSale.items.splice(index, 1);
        this.updateDisplay();
        this.showAlert('Item removido da venda', 'info');
    }

    updateItemQuantity(index, newQuantity) {
        const item = this.currentSale.items[index];
        
        if (newQuantity <= 0) {
            this.removeItemFromSale(index);
            return;
        }
        
        if (newQuantity > item.max_quantity) {
            this.showAlert('Quantidade maior que o estoque disponível', 'warning');
            return;
        }

        item.quantity = newQuantity;
        item.subtotal = item.quantity * item.unit_price;
        this.updateDisplay();
    }

    updateDisplay() {
        this.calculateTotal();
        this.renderSaleItems();
        this.updateFinalizeSaleButton();
    }

    calculateTotal() {
        this.currentSale.total = this.currentSale.items.reduce((total, item) => {
            return total + item.subtotal;
        }, 0);

        document.getElementById('saleTotal').textContent = `R$ ${this.currentSale.total.toFixed(2)}`;
    }

    renderSaleItems() {
        const itemsDiv = document.getElementById('saleItems');
        
        if (this.currentSale.items.length === 0) {
            itemsDiv.innerHTML = '<p class="text-muted text-center">Nenhum item adicionado</p>';
            return;
        }

        itemsDiv.innerHTML = this.currentSale.items.map((item, index) => `
            <div class="sale-item">
                <div class="d-flex justify-content-between align-items-start">
                    <div class="flex-grow-1">
                        <strong>${item.name}</strong><br>
                        <small class="text-muted">Código: ${item.internal_code}</small><br>
                        <small>R$ ${item.unit_price.toFixed(2)} cada</small>
                    </div>
                    <div class="text-end">
                        <div class="quantity-controls mb-2">
                            <button class="btn btn-sm btn-outline-secondary quantity-btn" 
                                    onclick="salesManager.updateItemQuantity(${index}, ${item.quantity - 1})">
                                <i class="fas fa-minus"></i>
                            </button>
                            <input type="number" class="quantity-input" 
                                   value="${item.quantity}" min="1" max="${item.max_quantity}"
                                   onchange="salesManager.updateItemQuantity(${index}, parseInt(this.value))">
                            <button class="btn btn-sm btn-outline-secondary quantity-btn" 
                                    onclick="salesManager.updateItemQuantity(${index}, ${item.quantity + 1})">
                                <i class="fas fa-plus"></i>
                            </button>
                        </div>
                        <div>
                            <strong>R$ ${item.subtotal.toFixed(2)}</strong>
                            <button class="btn btn-sm btn-outline-danger ms-2" 
                                    onclick="salesManager.removeItemFromSale(${index})">
                                <i class="fas fa-trash"></i>
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `).join('');
    }

    updateFinalizeSaleButton() {
        const finalizeBtn = document.getElementById('finalizeSaleBtn');
        finalizeBtn.disabled = this.currentSale.items.length === 0;
    }

    clearSearch() {
        document.getElementById('productSearch').value = '';
        this.hideProductResults();
        this.selectedProduct = null;
        this.updateAddButton();
        // Focus back to search input
        document.getElementById('productSearch').focus();
    }

    clearSale() {
        if (this.currentSale.items.length === 0) {
            return;
        }

        if (confirm('Tem certeza que deseja limpar a venda atual?')) {
            this.currentSale = { items: [], total: 0 };
            this.updateDisplay();
            this.clearSearch();
            this.showAlert('Venda limpa', 'info');
        }
    }

    async finalizeSale() {
        if (this.currentSale.items.length === 0) {
            this.showAlert('Adicione itens à venda primeiro', 'warning');
            return;
        }

        const paymentMethod = document.getElementById('paymentMethod').value;
        
        if (!paymentMethod) {
            this.showAlert('Selecione uma forma de pagamento', 'warning');
            return;
        }

        // Disable button to prevent double-click
        const finalizeBtn = document.getElementById('finalizeSaleBtn');
        const originalText = finalizeBtn.innerHTML;
        finalizeBtn.disabled = true;
        finalizeBtn.innerHTML = '<span class="spinner"></span> Processando...';

        try {
            const response = await fetch('/api/complete_sale', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    items: this.currentSale.items,
                    total: this.currentSale.total,
                    payment_method: paymentMethod
                })
            });

            const result = await response.json();

            if (result.success) {
                this.showAlert('Venda finalizada com sucesso!', 'success');
                // Redirect to receipt
                window.location.href = `/sale/${result.sale_id}/receipt`;
            } else {
                this.showAlert(result.message || 'Erro ao finalizar venda', 'error');
            }
        } catch (error) {
            console.error('Error finalizing sale:', error);
            this.showAlert('Erro ao processar venda', 'error');
        } finally {
            finalizeBtn.disabled = false;
            finalizeBtn.innerHTML = originalText;
        }
    }

    showAlert(message, type = 'info') {
        // Create alert element
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type === 'error' ? 'danger' : type} alert-dismissible fade show`;
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;

        // Insert at the beginning of main content
        const main = document.querySelector('main');
        main.insertBefore(alertDiv, main.firstChild);

        // Auto-dismiss after 5 seconds
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, 5000);
    }
}

// Initialize sales manager when page loads
let salesManager;
document.addEventListener('DOMContentLoaded', () => {
    salesManager = new SalesManager();
});
