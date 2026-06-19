/* ============================================
   OBS — Login JavaScript
   Corporate interactions & subtle animations
   ============================================ */

document.addEventListener('DOMContentLoaded', () => {

    /* ── Role Selector ────────────────────── */
    const roleBtns = document.querySelectorAll('.role-btn');
    const usernameInput = document.getElementById('username');
    const passwordInput = document.getElementById('password');

    const rolePrefills = {
        admin:    { u: 'admin',       p: 'admin123' },
        academic: { u: 'prof.yilmaz', p: 'acad123'  },
        student:  { u: 'ogr.001',     p: 'ogr123'   }
    };

    roleBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            roleBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            const role = btn.dataset.role;
            if (rolePrefills[role] && usernameInput.value === '') {
                usernameInput.value = rolePrefills[role].u;
                passwordInput.value = rolePrefills[role].p;
                animateInput(usernameInput);
                animateInput(passwordInput);
            }
        });
    });

    /* ── Toggle Password Visibility ──────── */
    const toggleBtn = document.getElementById('togglePassword');
    if (toggleBtn) {
        toggleBtn.addEventListener('click', () => {
            const isPassword = passwordInput.type === 'password';
            passwordInput.type = isPassword ? 'text' : 'password';
            toggleBtn.querySelector('i').className = isPassword
                ? 'fa-solid fa-eye-slash'
                : 'fa-solid fa-eye';
        });
    }

    /* ── Form Submit — Loading State ──────── */
    const loginForm = document.getElementById('loginForm');
    const loginBtn  = document.getElementById('loginBtn');

    if (loginForm) {
        loginForm.addEventListener('submit', (e) => {
            const u = usernameInput.value.trim();
            const p = passwordInput.value;
            if (!u || !p) {
                e.preventDefault();
                shakeForm();
                return;
            }
            if (loginBtn) {
                loginBtn.classList.add('loading');
                loginBtn.disabled = true;
            }
        });
    }

    /* ── Input Focus Animation ────────────── */
    document.querySelectorAll('.input-wrap input').forEach(input => {
        input.addEventListener('focus', () => {
            input.closest('.input-wrap').style.transform = 'translateY(-1px)';
        });
        input.addEventListener('blur', () => {
            input.closest('.input-wrap').style.transform = '';
        });
    });

    /* ── Auto-dismiss flash alerts ────────── */
    document.querySelectorAll('.login-alert').forEach(alert => {
        setTimeout(() => fadeOut(alert), 4500);
    });

    /* ── Helpers ──────────────────────────── */
    function animateInput(el) {
        el.style.transition = 'all .25s ease';
        el.style.transform = 'scale(.98)';
        setTimeout(() => { el.style.transform = ''; }, 200);
    }

    function shakeForm() {
        const card = document.querySelector('.login-form-card');
        card.style.animation = 'none';
        card.offsetHeight; // reflow
        card.style.animation = 'shake .4s ease';
    }

    function fadeOut(el) {
        el.style.transition = 'opacity .4s ease, transform .4s ease';
        el.style.opacity = '0';
        el.style.transform = 'translateY(-6px)';
        setTimeout(() => el.remove(), 400);
    }
});

/* ── Shake Keyframe (injected) ────────────── */
const style = document.createElement('style');
style.textContent = `
@keyframes shake {
    0%,100% { transform: translateX(0); }
    20%      { transform: translateX(-6px); }
    40%      { transform: translateX(6px); }
    60%      { transform: translateX(-4px); }
    80%      { transform: translateX(4px); }
}`;
document.head.appendChild(style);
