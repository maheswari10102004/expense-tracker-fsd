document.addEventListener('DOMContentLoaded', () => {
    const loginForm = document.querySelector('#loginForm');
    const usernameInput = document.querySelector('#username');
    const passwordInput = document.querySelector('#password');
    const togglePassword = document.querySelector('#togglePassword');

    // Toggle Password Visibility
    if (togglePassword) {
        togglePassword.addEventListener('click', () => {
            const type = passwordInput.getAttribute('type') === 'password' ? 'text' : 'password';
            passwordInput.setAttribute('type', type);
            togglePassword.classList.toggle('fa-eye-slash');
        });
    }

    // Simple Validation
    if (loginForm) {
        loginForm.addEventListener('submit', (e) => {
            if (!usernameInput.value || !passwordInput.value) {
                e.preventDefault();
                alert('Please fill in both fields.');
            }
        });
    }

    // Floating label animation
    document.querySelectorAll('.form-input').forEach(input => {
        input.addEventListener('focus', () => input.parentElement.classList.add('active'));
        input.addEventListener('blur', () => {
            if (input.value === '') input.parentElement.classList.remove('active');
        });
    });
});
