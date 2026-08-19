/* ============================================
   Yağız Digital — Website interactions
   ============================================ */

document.addEventListener('DOMContentLoaded', () => {
    const slides = document.querySelectorAll('.hero-slide');
    const dots = document.querySelectorAll('.hero-dots button');
    const title = document.getElementById('heroTitle');
    const description = document.getElementById('heroDescription');

    const heroContent = [
        {
            title: 'Dijital ürünlerinizi kurumsal ölçekte tasarlıyor ve geliştiriyoruz.',
            description: 'Yağız Digital, büyüyen şirketler için güvenli, ölçeklenebilir ve premium kullanıcı deneyimine sahip web, mobil ve bulut çözümleri üretir.'
        },
        {
            title: 'Yazılım ekiplerinize hız, kalite ve sürdürülebilir mimari kazandırıyoruz.',
            description: 'Ürün stratejisinden DevOps süreçlerine kadar modern teknoloji yığınlarıyla ölçülebilir iş sonuçları oluşturuyoruz.'
        },
        {
            title: 'Markanıza yakışan premium arayüzleri güçlü altyapılarla birleştiriyoruz.',
            description: 'Kurumsal web platformları, müşteri portalları ve veri odaklı paneller için uçtan uca teslim modeli sunuyoruz.'
        }
    ];

    let activeSlide = 0;
    let slideTimer;

    function showSlide(index) {
        activeSlide = index;
        slides.forEach((slide, slideIndex) => slide.classList.toggle('active', slideIndex === index));
        dots.forEach((dot, dotIndex) => dot.classList.toggle('active', dotIndex === index));

        if (title && description && heroContent[index]) {
            title.textContent = heroContent[index].title;
            description.textContent = heroContent[index].description;
        }
    }

    function startCarousel() {
        slideTimer = setInterval(() => {
            showSlide((activeSlide + 1) % slides.length);
        }, 5000);
    }

    dots.forEach(dot => {
        dot.addEventListener('click', () => {
            clearInterval(slideTimer);
            showSlide(Number(dot.dataset.slide));
            startCarousel();
        });
    });

    if (slides.length > 1) {
        startCarousel();
    }

    const passwordInput = document.getElementById('password');
    const toggleBtn = document.getElementById('togglePassword');
    if (toggleBtn && passwordInput) {
        toggleBtn.addEventListener('click', () => {
            const isPassword = passwordInput.type === 'password';
            passwordInput.type = isPassword ? 'text' : 'password';
            toggleBtn.querySelector('i').className = isPassword ? 'fa-solid fa-eye-slash' : 'fa-solid fa-eye';
        });
    }

    const loginForm = document.getElementById('loginForm');
    const loginBtn = document.getElementById('loginBtn');
    const usernameInput = document.getElementById('username');
    if (loginForm) {
        loginForm.addEventListener('submit', (event) => {
            if (!usernameInput.value.trim() || !passwordInput.value) {
                event.preventDefault();
                loginForm.animate([
                    { transform: 'translateX(0)' },
                    { transform: 'translateX(-8px)' },
                    { transform: 'translateX(8px)' },
                    { transform: 'translateX(0)' }
                ], { duration: 320, easing: 'ease' });
                return;
            }
            if (loginBtn) {
                loginBtn.classList.add('loading');
                loginBtn.disabled = true;
            }
        });
    }
});
