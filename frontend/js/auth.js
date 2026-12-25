// Authentication Functions
const auth = {
    currentUser: null,
    
    init() {
        const savedUser = localStorage.getItem('currentUser');
        if (savedUser) {
            this.currentUser = JSON.parse(savedUser);
            this.redirect();
        }
        
        this.setupEventListeners();
    },
    
    setupEventListeners() {
        // Tab switching
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const tabName = e.target.dataset.tab;
                this.switchTab(tabName);
            });
        });
        
        // Login form
        const loginForm = document.getElementById('loginForm');
        if (loginForm) {
            loginForm.addEventListener('submit', (e) => this.handleLogin(e));
        }
        
        // Register form
        const registerForm = document.getElementById('registerForm');
        if (registerForm) {
            registerForm.addEventListener('submit', (e) => this.handleRegister(e));
        }
    },
    
    switchTab(tabName) {
        // Update tabs
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');
        
        // Update forms
        document.querySelectorAll('.auth-form').forEach(form => {
            form.classList.remove('active');
        });
        document.getElementById(`${tabName}Form`).classList.add('active');
    },
    
    async handleLogin(e) {
        e.preventDefault();
        const errorDiv = document.getElementById('loginError');
        
        try {
            errorDiv.textContent = '';
            const username = document.getElementById('loginUsername').value;
            const password = document.getElementById('loginPassword').value;
            
            const result = await api.auth.login(username, password);
            
            this.currentUser = result.user;
            localStorage.setItem('currentUser', JSON.stringify(this.currentUser));
            
            this.redirect();
        } catch (error) {
            errorDiv.textContent = error.message || 'Login failed';
        }
    },
    
    async handleRegister(e) {
        e.preventDefault();
        const errorDiv = document.getElementById('registerError');
        
        try {
            errorDiv.textContent = '';
            const username = document.getElementById('registerUsername').value;
            const email = document.getElementById('registerEmail').value;
            const password = document.getElementById('registerPassword').value;
            const fullName = document.getElementById('registerFullName').value;
            
            const result = await api.auth.register(username, email, password, fullName);
            
            this.currentUser = result.user;
            localStorage.setItem('currentUser', JSON.stringify(this.currentUser));
            
            this.redirect();
        } catch (error) {
            errorDiv.textContent = error.message || 'Registration failed';
        }
    },
    
    redirect() {
    if (this.currentUser && !window.location.pathname.includes('/pages/')) {
        window.location.href = '/pages/dashboard.html';
        }
    },
    
    logout() {
        localStorage.removeItem('currentUser');
        this.currentUser = null;
        window.location.href = '../index.html';
    }
};

// Initialize auth when page loads
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => auth.init());
} else {
    auth.init();
}
