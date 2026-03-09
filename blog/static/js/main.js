/* ============================================================
   MSS UEMK Blog Platform — Main JavaScript
   Handles: Mobile nav, fade-in animations, search, tabs, toast
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {
    // ---- Mobile Navigation Toggle ----
    const mobileToggle = document.getElementById('mobile-toggle');
    const navLinks = document.getElementById('nav-links');

    if (mobileToggle && navLinks) {
        mobileToggle.addEventListener('click', () => {
            navLinks.classList.toggle('open');
            const spans = mobileToggle.querySelectorAll('span');
            if (navLinks.classList.contains('open')) {
                spans[0].style.transform = 'rotate(45deg) translate(5px, 5px)';
                spans[1].style.opacity = '0';
                spans[2].style.transform = 'rotate(-45deg) translate(5px, -5px)';
            } else {
                spans[0].style.transform = '';
                spans[1].style.opacity = '';
                spans[2].style.transform = '';
            }
        });

        // Close nav on link click
        navLinks.querySelectorAll('a').forEach(link => {
            link.addEventListener('click', () => {
                navLinks.classList.remove('open');
                const spans = mobileToggle.querySelectorAll('span');
                spans[0].style.transform = '';
                spans[1].style.opacity = '';
                spans[2].style.transform = '';
            });
        });
    }

    // ---- Intersection Observer: Fade-in Animation ----
    const fadeElements = document.querySelectorAll('.fade-in');
    if (fadeElements.length > 0) {
        const fadeObserver = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        entry.target.classList.add('visible');
                        fadeObserver.unobserve(entry.target);
                    }
                });
            },
            { threshold: 0.1, rootMargin: '0px 0px -40px 0px' }
        );

        fadeElements.forEach((el) => fadeObserver.observe(el));
    }

    // ---- Header Scroll Effect ----
    const header = document.getElementById('header');
    if (header) {
        let lastScroll = 0;
        window.addEventListener('scroll', () => {
            const currentScroll = window.pageYOffset;
            if (currentScroll > 50) {
                header.style.background = 'rgba(5, 5, 5, 0.95)';
            } else {
                header.style.background = '';
            }
            lastScroll = currentScroll;
        }, { passive: true });
    }

    // ---- Homepage Category Tabs ----
    const homeTabs = document.querySelectorAll('#home-tabs .category-tab');
    const postsGrid = document.getElementById('posts-grid');

    if (homeTabs.length > 0 && postsGrid) {
        homeTabs.forEach(tab => {
            tab.addEventListener('click', () => {
                homeTabs.forEach(t => t.classList.remove('active'));
                tab.classList.add('active');

                const filter = tab.dataset.filter;
                const cards = postsGrid.querySelectorAll('.card');

                cards.forEach(card => {
                    if (filter === 'all' || card.dataset.type === filter) {
                        card.style.display = '';
                        requestAnimationFrame(() => card.classList.add('visible'));
                    } else {
                        card.style.display = 'none';
                    }
                });
            });
        });
    }

    // ---- Sidebar Search (Homepage) ----
    const sidebarSearch = document.getElementById('sidebar-search');
    if (sidebarSearch) {
        let timer;
        sidebarSearch.addEventListener('input', () => {
            clearTimeout(timer);
            timer = setTimeout(() => {
                const query = sidebarSearch.value.trim();
                if (query.length >= 2) {
                    window.location.href = `/blogs?search=${encodeURIComponent(query)}`;
                }
            }, 700);
        });

        sidebarSearch.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                const query = sidebarSearch.value.trim();
                if (query) {
                    window.location.href = `/blogs?search=${encodeURIComponent(query)}`;
                }
            }
        });
    }

    // ---- Newsletter Form ----
    const newsletterForm = document.getElementById('newsletter-form');
    if (newsletterForm) {
        newsletterForm.addEventListener('submit', (e) => {
            e.preventDefault();
            showToast('Thanks for subscribing! 🎉', 'success');
            newsletterForm.reset();
        });
    }
});

// ---- Toast Notification ----
function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    if (!toast) return;
    toast.textContent = message;
    toast.className = `toast ${type} show`;
    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

// Make showToast available globally
window.showToast = showToast;
