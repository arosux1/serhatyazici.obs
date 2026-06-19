/* ============================================
   OBS — Main Dashboard JavaScript
   Animations, modals, interactions
   ============================================ */

document.addEventListener('DOMContentLoaded', () => {

    /* ── Animate page elements on load ────── */
    animateOnLoad();

    /* ── Stat counters ────────────────────── */
    animateCounters();

    /* ── Alert auto-dismiss ───────────────── */
    setupAlerts();

    /* ── Modal system ─────────────────────── */
    setupModals();

    /* ── Confirm dialogs ──────────────────── */
    setupConfirm();

    /* ── Table search ─────────────────────── */
    setupTableSearch();

    /* ── Progress bars ────────────────────── */
    animateProgressBars();

    /* ── Active nav item ──────────────────── */
    setActiveNav();
});

/* ── Page fade-in ─────────────────────────── */
function animateOnLoad() {
    const items = document.querySelectorAll('.animate-in');
    items.forEach((el, i) => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(16px)';
        setTimeout(() => {
            el.style.transition = 'opacity .4s ease, transform .4s ease';
            el.style.opacity = '1';
            el.style.transform = 'translateY(0)';
        }, 60 + i * 55);
    });
}

/* ── Stat number counter animation ───────── */
function animateCounters() {
    document.querySelectorAll('.stat-value[data-target]').forEach(el => {
        const target = parseFloat(el.dataset.target);
        const isDecimal = el.dataset.decimal === 'true';
        const duration = 900;
        const start = performance.now();

        const tick = (now) => {
            const elapsed = now - start;
            const progress = Math.min(elapsed / duration, 1);
            const ease = 1 - Math.pow(1 - progress, 3); // easeOutCubic
            const current = target * ease;

            el.textContent = isDecimal
                ? current.toFixed(2)
                : Math.round(current).toString();

            if (progress < 1) requestAnimationFrame(tick);
        };

        requestAnimationFrame(tick);
    });
}

/* ── Flash alerts ─────────────────────────── */
function setupAlerts() {
    document.querySelectorAll('.alert').forEach(alert => {
        // Close button
        const closeBtn = alert.querySelector('.alert-close');
        if (closeBtn) {
            closeBtn.addEventListener('click', () => dismissAlert(alert));
        }
        // Auto dismiss after 5s
        setTimeout(() => dismissAlert(alert), 5000);
    });
}

function dismissAlert(alert) {
    alert.style.transition = 'opacity .3s ease, transform .3s ease, max-height .3s ease, margin .3s ease, padding .3s ease';
    alert.style.opacity = '0';
    alert.style.transform = 'translateY(-6px)';
    alert.style.maxHeight = '0';
    alert.style.marginBottom = '0';
    alert.style.padding = '0';
    setTimeout(() => alert.remove(), 320);
}

/* ── Modal System ─────────────────────────── */
function setupModals() {
    // Open triggers
    document.querySelectorAll('[data-modal-open]').forEach(trigger => {
        trigger.addEventListener('click', () => {
            const id = trigger.dataset.modalOpen;
            openModal(id);
        });
    });

    // Close triggers
    document.querySelectorAll('[data-modal-close]').forEach(trigger => {
        trigger.addEventListener('click', () => {
            const id = trigger.dataset.modalClose;
            closeModal(id);
        });
    });

    // Close on overlay click
    document.querySelectorAll('.modal-overlay').forEach(overlay => {
        overlay.addEventListener('click', (e) => {
            if (e.target === overlay) closeModal(overlay.id);
        });
    });

    // ESC key
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            document.querySelectorAll('.modal-overlay.open').forEach(o => closeModal(o.id));
        }
    });
}

function openModal(id) {
    const overlay = document.getElementById(id);
    if (overlay) {
        overlay.classList.add('open');
        document.body.style.overflow = 'hidden';
    }
}

function closeModal(id) {
    const overlay = document.getElementById(id);
    if (overlay) {
        overlay.classList.remove('open');
        document.body.style.overflow = '';
    }
}

/* ── Confirm Dialogs ──────────────────────── */
function setupConfirm() {
    let pendingForm = null;

    document.querySelectorAll('[data-confirm]').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            const msg = btn.dataset.confirm || 'Bu işlemi onaylıyor musunuz?';
            const form = btn.closest('form') || document.getElementById(btn.dataset.confirmForm);

            pendingForm = form || null;
            showConfirm(msg);
        });
    });

    const confirmOverlay = document.getElementById('confirmOverlay');
    if (!confirmOverlay) return;

    const confirmOk  = document.getElementById('confirmOk');
    const confirmNo  = document.getElementById('confirmNo');
    const confirmMsg = document.getElementById('confirmMsg');

    document.querySelectorAll('[data-confirm]').forEach(btn => {
        btn.addEventListener('click', () => {
            if (confirmMsg) confirmMsg.textContent = btn.dataset.confirm || 'Bu işlemi onaylıyor musunuz?';
        });
    });

    if (confirmOk) {
        confirmOk.addEventListener('click', () => {
            confirmOverlay.classList.remove('show');
            if (pendingForm) pendingForm.submit();
        });
    }

    if (confirmNo) {
        confirmNo.addEventListener('click', () => {
            confirmOverlay.classList.remove('show');
            pendingForm = null;
        });
    }

    function showConfirm(msg) {
        if (confirmMsg) confirmMsg.textContent = msg;
        confirmOverlay.classList.add('show');
    }
}

/* ── Table Search ─────────────────────────── */
function setupTableSearch() {
    const searchInput = document.getElementById('tableSearch');
    if (!searchInput) return;

    const table = document.querySelector(searchInput.dataset.table || 'table');
    if (!table) return;

    const tbody = table.querySelector('tbody');

    searchInput.addEventListener('input', () => {
        const q = searchInput.value.toLowerCase();
        Array.from(tbody.rows).forEach(row => {
            const text = row.textContent.toLowerCase();
            row.style.display = text.includes(q) ? '' : 'none';
        });
    });
}

/* ── Progress Bars ────────────────────────── */
function animateProgressBars() {
    document.querySelectorAll('.progress-bar-fill').forEach(bar => {
        const target = bar.dataset.width || bar.style.width;
        bar.style.width = '0';
        setTimeout(() => {
            bar.style.transition = 'width .8s cubic-bezier(.4,0,.2,1)';
            bar.style.width = target;
        }, 200);
    });
}

/* ── Active Nav ───────────────────────────── */
function setActiveNav() {
    const path = window.location.pathname;
    document.querySelectorAll('.nav-item[href]').forEach(link => {
        if (link.getAttribute('href') === path) {
            link.classList.add('active');
        }
    });
}

/* ── Global Helper: Pre-fill form field ───── */
window.fillField = function(fieldId, value) {
    const field = document.getElementById(fieldId);
    if (field) field.value = value;
};

/* ── Tab switching ────────────────────────── */
document.querySelectorAll('.tab-btn[data-tab]').forEach(btn => {
    btn.addEventListener('click', () => {
        const group = btn.closest('[data-tab-group]');
        const target = btn.dataset.tab;

        group.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');

        document.querySelectorAll('.tab-panel').forEach(panel => {
            panel.style.display = panel.dataset.tabPanel === target ? '' : 'none';
        });
    });
});
