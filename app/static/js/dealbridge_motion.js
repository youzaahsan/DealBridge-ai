/**
 * DealBridge AI — GSAP + ScrollTrigger Motion System
 * Provides cinematic scroll-triggered animations, multi-layer parallax,
 * subtle 3D perspective transforms, and scrubbed timelines across existing pages.
 * Automatically disables/reverts under `prefers-reduced-motion: reduce` and scales by viewport.
 */
(function () {
    'use strict';

    if (typeof window.gsap === 'undefined' || typeof window.ScrollTrigger === 'undefined') {
        return;
    }

    const gsap = window.gsap;
    const ScrollTrigger = window.ScrollTrigger;

    gsap.registerPlugin(ScrollTrigger);
    ScrollTrigger.config({
        ignoreMobileResize: true,
        limitCallbacks: true
    });

    const mm = gsap.matchMedia();

    function animateCountElement(el) {
        const target = parseInt(el.getAttribute('data-count'), 10);
        if (Number.isNaN(target)) return;
        const suffixSingular = el.getAttribute('data-suffix-singular');
        const suffixPlural = el.getAttribute('data-suffix-plural');
        const counter = { val: 0 };

        return gsap.to(counter, {
            val: target,
            duration: 0.75,
            ease: 'power2.out',
            onUpdate: function () {
                const n = Math.round(counter.val);
                if (suffixSingular && suffixPlural) {
                    el.textContent = n + ' ' + (n === 1 ? suffixSingular : suffixPlural);
                } else {
                    el.textContent = String(n);
                }
            }
        });
    }

    function initMotionProfile(profile) {
        const isDesktop = profile === 'desktop';
        const isTablet = profile === 'tablet';
        const isMobile = profile === 'mobile';
        const intensity = isDesktop ? 1 : isTablet ? 0.6 : 0.35;

        // ============================================================
        // 1. HERO: ENTRANCE, AMBIENT FLOAT & MULTI-LAYER 3D SCRUB
        // ============================================================
        const heroSection = document.getElementById('hero-section');
        if (heroSection) {
            const heroCopyItems = heroSection.querySelectorAll('.hero-copy-item');
            if (heroCopyItems.length) {
                gsap.from(heroCopyItems, {
                    y: isMobile ? 8 : 14,
                    duration: 0.45,
                    stagger: 0.04,
                    ease: 'power2.out',
                    clearProps: 'transform'
                });
            }

            const heroCard = heroSection.querySelector('.hero-3d-card');
            if (heroCard) {
                gsap.from(heroCard, {
                    y: isMobile ? 8 : 12,
                    scale: 0.985,
                    duration: 0.5,
                    ease: 'power2.out',
                    clearProps: 'transform'
                });
            }

            // Subtle ambient floating motion on decorative HUD badges (desktop/tablet)
            if (!isMobile) {
                const phoneHud = heroSection.querySelector('.hero-hud-phone');
                const shieldHud = heroSection.querySelector('.hero-hud-shield');
                if (phoneHud) {
                    gsap.to(phoneHud, {
                        yPercent: -6,
                        duration: 2.8,
                        repeat: -1,
                        yoyo: true,
                        ease: 'sine.inOut'
                    });
                }
                if (shieldHud) {
                    gsap.to(shieldHud, {
                        yPercent: 6,
                        duration: 3.2,
                        repeat: -1,
                        yoyo: true,
                        ease: 'sine.inOut'
                    });
                }
            }

            // Scroll-controlled scrubbed multi-layer 3D hero timeline
            const heroTl = gsap.timeline({
                scrollTrigger: {
                    trigger: heroSection,
                    start: 'top top',
                    end: 'bottom top',
                    scrub: isDesktop ? 0.65 : 0.45,
                    invalidateOnRefresh: true
                }
            });

            const orbBack = heroSection.querySelector('.hero-orb-back');
            const orbFront = heroSection.querySelector('.hero-orb-front');
            const copyLayer = heroSection.querySelector('.hero-copy-layer');
            const imageDepth = heroSection.querySelector('.hero-image-depth');
            const circuitOverlay = heroSection.querySelector('.hero-circuit-overlay');
            const circuitTraces = heroSection.querySelectorAll('.hero-circuit-trace');
            const circuitWarm = heroSection.querySelectorAll('.hero-circuit-trace-warm');
            const circuitNodes = heroSection.querySelectorAll('.hero-circuit-node');
            const shieldDepth = heroSection.querySelector('.hero-shield-depth');
            const phoneDepth = heroSection.querySelector('.hero-phone-depth');
            const hudPhone = heroSection.querySelector('.hero-hud-phone');
            const hudShield = heroSection.querySelector('.hero-hud-shield');
            const searchDepth = heroSection.querySelector('.hero-search-depth');
            const bridge = heroSection.querySelector('.hero-transition-bridge');

            if (orbBack) {
                heroTl.to(orbBack, { y: 60 * intensity, x: -24 * intensity, ease: 'none' }, 0);
            }
            if (orbFront) {
                heroTl.to(orbFront, { y: -42 * intensity, x: 20 * intensity, ease: 'none' }, 0);
            }
            if (copyLayer) {
                heroTl.to(copyLayer, { y: -32 * intensity, opacity: 0.84, ease: 'none' }, 0);
            }
            if (heroCard) {
                heroTl.to(heroCard, {
                    y: 14 * intensity,
                    rotateX: isDesktop ? 4.5 : isTablet ? 2.2 : 0,
                    rotateY: isDesktop ? -3.4 : isTablet ? -1.6 : 0,
                    ease: 'none'
                }, 0);
            }
            if (imageDepth) {
                heroTl.to(imageDepth, {
                    scale: isDesktop ? 1.078 : isTablet ? 1.045 : 1.022,
                    y: -10 * intensity,
                    ease: 'none'
                }, 0);
            }
            if (circuitOverlay) {
                heroTl.to(circuitOverlay, {
                    scale: isDesktop ? 1.078 : isTablet ? 1.045 : 1.022,
                    y: -10 * intensity,
                    opacity: isMobile ? 0.42 : 0.66,
                    ease: 'none'
                }, 0);
            }
            if (circuitTraces.length) {
                heroTl.to(circuitTraces, { strokeDashoffset: 0, ease: 'none' }, 0);
            }
            if (circuitWarm.length) {
                heroTl.to(circuitWarm, { strokeDashoffset: 0, ease: 'none' }, 0);
            }
            if (circuitNodes.length) {
                heroTl.to(circuitNodes, { opacity: 0.92, scale: 1.18, ease: 'none' }, 0);
            }
            if (shieldDepth && !isMobile) {
                heroTl.to(shieldDepth, {
                    x: -10 * intensity,
                    y: -18 * intensity,
                    z: 28,
                    rotateY: 5 * intensity,
                    opacity: 0.72,
                    ease: 'none'
                }, 0);
            }
            if (phoneDepth && !isMobile) {
                heroTl.to(phoneDepth, {
                    x: 8 * intensity,
                    y: -22 * intensity,
                    z: 36,
                    rotateZ: -2.8 * intensity,
                    rotateY: 6 * intensity,
                    opacity: 0.74,
                    ease: 'none'
                }, 0);
            }
            if (hudPhone && !isMobile) {
                heroTl.to(hudPhone, {
                    x: 6 * intensity,
                    y: -26 * intensity,
                    z: 48,
                    rotateZ: -2.4 * intensity,
                    rotateY: 4.5 * intensity,
                    ease: 'none'
                }, 0);
            }
            if (hudShield && !isMobile) {
                heroTl.to(hudShield, {
                    x: -8 * intensity,
                    y: -16 * intensity,
                    z: 34,
                    rotateZ: 1.6 * intensity,
                    rotateY: -3.5 * intensity,
                    ease: 'none'
                }, 0);
            }
            if (searchDepth) {
                heroTl.to(searchDepth, {
                    y: -8 * intensity,
                    z: isMobile ? 0 : 54,
                    ease: 'none'
                }, 0);
            }
            if (bridge) {
                heroTl.to(bridge, { opacity: 1, ease: 'none' }, 0);
            }
        }

        // ============================================================
        // 2. FEATURE CARDS ROW (Staggered Icon & Arrow Lift, Aligned Base)
        // ============================================================
        const featureSection = document.getElementById('feature-cards-section');
        if (featureSection) {
            const featureIcons = featureSection.querySelectorAll('.feature-card-icon');
            const featureArrows = featureSection.querySelectorAll('.feature-connector-arrow');
            if (featureIcons.length) {
                gsap.from(featureIcons, {
                    scale: 0.84,
                    y: 10,
                    opacity: 0,
                    duration: 0.55,
                    stagger: 0.08,
                    ease: 'back.out(1.4)',
                    scrollTrigger: {
                        trigger: featureSection,
                        start: 'top 86%',
                        toggleActions: 'play none none reverse'
                    }
                });
            }
            if (featureArrows.length && isDesktop) {
                gsap.from(featureArrows, {
                    scale: 0.5,
                    opacity: 0,
                    duration: 0.4,
                    stagger: 0.1,
                    delay: 0.15,
                    ease: 'back.out(1.8)',
                    scrollTrigger: {
                        trigger: featureSection,
                        start: 'top 84%',
                        toggleActions: 'play none none reverse'
                    }
                });
            }
        }

        // ============================================================
        // 2B. CINEMATIC PINNED STORYTELLING STAGE (#cinema-story-stage)
        // ============================================================
        const storyStage = document.getElementById('cinema-story-stage');
        if (storyStage) {
            const bgGrid = storyStage.querySelector('.cinema-bg-grid');
            const beats = storyStage.querySelectorAll('.cinema-beat');
            const telemetryCount = document.getElementById('cinema-telemetry-count');
            const telemetryLabel = document.getElementById('cinema-telemetry-label');
            const chapterPills = storyStage.querySelectorAll('.cinema-chapter-pill');
            const beatLabels = [
                '/ 03 · Product Discovery',
                '/ 03 · AI Matching Engine',
                '/ 03 · Offers & Deal Snapshot'
            ];

            if (isDesktop && beats.length >= 3) {
                const beat1 = beats[0];
                const beat2 = beats[1];
                const beat3 = beats[2];

                gsap.set(beat1, { autoAlpha: 1, y: 0, scale: 1 });
                gsap.set([beat2, beat3], { autoAlpha: 0, y: 34, scale: 0.98 });

                const deckCards = beat1.querySelectorAll('.cinema-deck-card');
                const beat1Title = beat1.querySelector('.cinema-beat-title');
                const reqNode = beat2.querySelector('.cinema-req-node');
                const matchBeams = beat2.querySelectorAll('.cinema-match-beam');
                const sellerNodes = beat2.querySelectorAll('.cinema-seller-node');
                const offerLeft = beat3.querySelector('.cinema-offer-left');
                const offerRight = beat3.querySelector('.cinema-offer-right');
                const dealSnap = beat3.querySelector('.cinema-deal-snapshot');
                const beat3Title = beat3.querySelector('.cinema-beat-title');

                const storyTl = gsap.timeline({
                    scrollTrigger: {
                        trigger: storyStage,
                        start: 'top 74px',
                        end: '+=1900',
                        pin: true,
                        pinSpacing: true,
                        scrub: 0.7,
                        anticipatePin: 1,
                        invalidateOnRefresh: true,
                        onUpdate: function (self) {
                            const p = self.progress;
                            const idx = p < 0.34 ? 0 : p < 0.68 ? 1 : 2;
                            if (telemetryCount) telemetryCount.textContent = '0' + (idx + 1);
                            if (telemetryLabel) telemetryLabel.textContent = beatLabels[idx];
                            chapterPills.forEach(function (pill, i) {
                                pill.classList.toggle('is-active', i === idx);
                            });
                        }
                    }
                });

                if (bgGrid) {
                    storyTl.to(bgGrid, { y: -64, ease: 'none', duration: 3 }, 0);
                }
                if (deckCards.length) {
                    storyTl.fromTo(
                        deckCards,
                        { y: 12, scale: 0.98, rotateY: 3 },
                        { y: -8, scale: 1.02, rotateY: -2, stagger: 0.08, duration: 0.75, ease: 'power1.inOut' },
                        0
                    );
                }
                if (beat1Title) {
                    storyTl.to(beat1Title, { y: -8, duration: 0.75, ease: 'none' }, 0);
                }

                // Transition Beat 1 -> Beat 2
                storyTl.to(beat1, { autoAlpha: 0, y: -32, scale: 0.96, duration: 0.3, ease: 'power2.in' }, 0.82);
                storyTl.to(beat2, { autoAlpha: 1, y: 0, scale: 1, duration: 0.35, ease: 'power2.out' }, 0.95);

                if (reqNode) {
                    storyTl.fromTo(reqNode, { y: 14, scale: 0.95 }, { y: 0, scale: 1, duration: 0.35, ease: 'power2.out' }, 1.02);
                }
                if (matchBeams.length) {
                    storyTl.fromTo(matchBeams, { strokeDashoffset: 240 }, { strokeDashoffset: 0, stagger: 0.08, duration: 0.5, ease: 'power2.out' }, 1.15);
                }
                if (sellerNodes.length) {
                    storyTl.fromTo(
                        sellerNodes,
                        { y: 20, opacity: 0, rotateX: 8 },
                        { y: 0, opacity: 1, rotateX: 0, stagger: 0.1, duration: 0.45, ease: 'power2.out' },
                        1.28
                    );
                }

                // Transition Beat 2 -> Beat 3
                storyTl.to(beat2, { autoAlpha: 0, y: -32, scale: 0.96, duration: 0.3, ease: 'power2.in' }, 1.9);
                storyTl.to(beat3, { autoAlpha: 1, y: 0, scale: 1, duration: 0.35, ease: 'power2.out' }, 2.04);

                if (offerLeft) {
                    storyTl.fromTo(offerLeft, { x: -48, opacity: 0 }, { x: 0, opacity: 1, duration: 0.42, ease: 'power2.out' }, 2.12);
                }
                if (offerRight) {
                    storyTl.fromTo(offerRight, { x: 48, opacity: 0 }, { x: 0, opacity: 1, duration: 0.42, ease: 'power2.out' }, 2.24);
                }
                if (dealSnap) {
                    storyTl.fromTo(dealSnap, { y: 26, scale: 0.93, opacity: 0 }, { y: 0, scale: 1, opacity: 1, duration: 0.45, ease: 'power2.out' }, 2.38);
                }
                if (beat3Title) {
                    storyTl.fromTo(beat3Title, { scale: 0.97 }, { scale: 1.02, duration: 0.75, ease: 'power1.out' }, 2.12);
                }
            } else {
                // Tablet / Mobile: stacked cards without scroll-pinning
                beats.forEach(function (beat) {
                    gsap.from(beat, {
                        y: 22,
                        opacity: 0,
                        duration: 0.5,
                        ease: 'power2.out',
                        clearProps: 'transform,opacity',
                        scrollTrigger: {
                            trigger: beat,
                            start: 'top 90%',
                            toggleActions: 'play none none reverse'
                        }
                    });
                });
                const mobileBeams = storyStage.querySelectorAll('.cinema-match-beam');
                if (mobileBeams.length) {
                    gsap.fromTo(
                        mobileBeams,
                        { strokeDashoffset: 240 },
                        {
                            strokeDashoffset: 0,
                            duration: 0.8,
                            stagger: 0.12,
                            ease: 'power2.out',
                            scrollTrigger: {
                                trigger: storyStage.querySelector('.cinema-beat-2') || storyStage,
                                start: 'top 86%',
                                toggleActions: 'play none none reverse'
                            }
                        }
                    );
                }
            }
        }

        // ============================================================
        // 2C. PINNED SPLIT-SCREEN SHOWCASE (#cinema-split-showcase)
        // ============================================================
        const splitStage = document.getElementById('cinema-split-showcase');
        if (splitStage) {
            const splitCopies = splitStage.querySelectorAll('.cinema-split-copy');
            const splitMedias = splitStage.querySelectorAll('.cinema-split-media');
            const splitDots = splitStage.querySelectorAll('.cinema-split-dot');
            const slideCount = Math.min(splitCopies.length, splitMedias.length);

            if (isDesktop && slideCount > 1) {
                splitCopies.forEach(function (copyEl, idx) {
                    gsap.set(copyEl, { autoAlpha: idx === 0 ? 1 : 0, y: idx === 0 ? 0 : 28 });
                });
                splitMedias.forEach(function (mediaEl, idx) {
                    gsap.set(mediaEl, {
                        zIndex: idx + 1,
                        clipPath: idx === 0 ? 'inset(0% 0% 0% 0%)' : 'inset(100% 0% 0% 0%)',
                        scale: idx === 0 ? 1 : 1.12
                    });
                });

                const splitTl = gsap.timeline({
                    scrollTrigger: {
                        trigger: splitStage,
                        start: 'top 74px',
                        end: '+=' + ((slideCount - 1) * 560),
                        pin: true,
                        pinSpacing: true,
                        scrub: 0.65,
                        anticipatePin: 1,
                        invalidateOnRefresh: true,
                        onUpdate: function (self) {
                            const activeIdx = Math.min(
                                slideCount - 1,
                                Math.floor(self.progress * slideCount)
                            );
                            splitDots.forEach(function (dot, i) {
                                dot.classList.toggle('is-active', i === activeIdx);
                            });
                        }
                    }
                });

                for (let i = 1; i < slideCount; i++) {
                    const offset = (i - 1) * 1.0;
                    splitTl.to(splitCopies[i - 1], { autoAlpha: 0, y: -26, duration: 0.42, ease: 'power2.in' }, offset + 0.12);
                    splitTl.to(splitCopies[i], { autoAlpha: 1, y: 0, duration: 0.52, ease: 'power2.out' }, offset + 0.34);
                    splitTl.to(
                        splitMedias[i],
                        { clipPath: 'inset(0% 0% 0% 0%)', scale: 1, duration: 0.85, ease: 'power2.inOut' },
                        offset + 0.1
                    );
                }
            } else {
                splitCopies.forEach(function (copyEl) {
                    gsap.from(copyEl, {
                        y: 18,
                        opacity: 0,
                        duration: 0.45,
                        ease: 'power2.out',
                        clearProps: 'transform,opacity',
                        scrollTrigger: {
                            trigger: copyEl,
                            start: 'top 92%',
                            toggleActions: 'play none none reverse'
                        }
                    });
                });
                splitMedias.forEach(function (mediaEl) {
                    gsap.from(mediaEl, {
                        y: 20,
                        scale: 0.97,
                        opacity: 0,
                        duration: 0.5,
                        ease: 'power2.out',
                        clearProps: 'transform,opacity',
                        scrollTrigger: {
                            trigger: mediaEl,
                            start: 'top 92%',
                            toggleActions: 'play none none reverse'
                        }
                    });
                });
            }
        }

        // ============================================================
        // 3. SMART AI REQUEST ENGINE (#ai-requirement)
        // ============================================================
        const aiSection = document.getElementById('ai-requirement');
        if (aiSection) {
            const aiTl = gsap.timeline({
                scrollTrigger: {
                    trigger: aiSection,
                    start: 'top 84%',
                    toggleActions: 'play none none reverse'
                }
            });
            const badge = aiSection.querySelector('.reveal-badge');
            const heading = aiSection.querySelector('.reveal-heading');
            const copy = aiSection.querySelector('.reveal-copy');
            const rfqBox = aiSection.querySelector('.reveal-rfq-box');

            if (badge) aiTl.from(badge, { y: 16, opacity: 0, duration: 0.45, ease: 'power2.out' }, 0);
            if (heading) aiTl.from(heading, { y: 24, opacity: 0, duration: 0.55, ease: 'power3.out' }, 0.06);
            if (copy) aiTl.from(copy, { y: 18, opacity: 0, duration: 0.5, ease: 'power2.out' }, 0.16);
            if (rfqBox) {
                aiTl.from(rfqBox, {
                    y: 28,
                    scale: 0.98,
                    rotateX: isDesktop ? 4 : 0,
                    transformPerspective: 1000,
                    opacity: 0,
                    duration: 0.65,
                    ease: 'power3.out'
                }, 0.22);
            }
        }

        // ============================================================
        // 4. EXPLORE POPULAR CATEGORIES + REAL COUNT REVEAL
        // ============================================================
        const categoriesSection = document.getElementById('popular-categories');
        if (categoriesSection) {
            const catHeader = categoriesSection.querySelector('.reveal-heading');
            const catSub = categoriesSection.querySelector('.reveal-copy');
            const catLink = categoriesSection.querySelector('.reveal-cta');
            const catCards = categoriesSection.querySelectorAll('.category-reveal-card');
            const catCounts = categoriesSection.querySelectorAll('.cat-item-count[data-count]');

            const headerTl = gsap.timeline({
                scrollTrigger: {
                    trigger: categoriesSection,
                    start: 'top 85%',
                    toggleActions: 'play none none reverse'
                }
            });
            if (catHeader) headerTl.from(catHeader, { y: 22, opacity: 0, duration: 0.5, ease: 'power3.out' }, 0);
            if (catSub) headerTl.from(catSub, { y: 16, opacity: 0, duration: 0.45, ease: 'power2.out' }, 0.1);
            if (catLink) headerTl.from(catLink, { x: 14, opacity: 0, duration: 0.45, ease: 'power2.out' }, 0.14);

            if (catCards.length) {
                gsap.from(catCards, {
                    y: isMobile ? 14 : 22,
                    scale: 0.97,
                    opacity: 0,
                    duration: 0.45,
                    stagger: { amount: 0.3, from: 'start' },
                    ease: 'power2.out',
                    clearProps: 'transform,opacity',
                    scrollTrigger: {
                        trigger: categoriesSection.querySelector('.categories-grid') || categoriesSection,
                        start: 'top 92%',
                        toggleActions: 'play none none reverse'
                    }
                });
            }

            if (catCounts.length) {
                ScrollTrigger.create({
                    trigger: categoriesSection.querySelector('.categories-grid') || categoriesSection,
                    start: 'top 90%',
                    once: true,
                    onEnter: function () {
                        catCounts.forEach(animateCountElement);
                    }
                });
            }
        }

        // ============================================================
        // 5. FEATURED MARKETPLACE DEALS (#featured-deals)
        // ============================================================
        const featuredSection = document.getElementById('featured-deals');
        if (featuredSection) {
            const fBadge = featuredSection.querySelector('.reveal-badge');
            const fHeading = featuredSection.querySelector('.reveal-heading');
            const fCopy = featuredSection.querySelector('.reveal-copy');
            const fCta = featuredSection.querySelector('.reveal-cta');
            const fCols = featuredSection.querySelectorAll('.featured-col-reveal');
            const fIcons = featuredSection.querySelectorAll('.featured-icon-parallax');
            const fFooter = featuredSection.querySelector('.featured-panel-footer');

            const fHeaderTl = gsap.timeline({
                scrollTrigger: {
                    trigger: featuredSection,
                    start: 'top 84%',
                    toggleActions: 'play none none reverse'
                }
            });
            if (fBadge) fHeaderTl.from(fBadge, { y: 14, opacity: 0, duration: 0.4, ease: 'power2.out' }, 0);
            if (fHeading) fHeaderTl.from(fHeading, { y: 24, opacity: 0, duration: 0.55, ease: 'power3.out' }, 0.06);
            if (fCopy) fHeaderTl.from(fCopy, { y: 18, opacity: 0, duration: 0.5, ease: 'power2.out' }, 0.14);
            if (fCta) fHeaderTl.from(fCta, { x: 16, opacity: 0, duration: 0.45, ease: 'power2.out' }, 0.16);

            if (fCols.length) {
                gsap.from(fCols, {
                    y: 26,
                    opacity: 0,
                    duration: 0.6,
                    stagger: 0.12,
                    ease: 'power3.out',
                    scrollTrigger: {
                        trigger: featuredSection.querySelector('.featured-deals-panel') || featuredSection,
                        start: 'top 82%',
                        toggleActions: 'play none none reverse'
                    }
                });
            }

            if (fIcons.length && !isMobile) {
                gsap.fromTo(
                    fIcons,
                    { y: 10 },
                    {
                        y: -10 * intensity,
                        ease: 'none',
                        scrollTrigger: {
                            trigger: featuredSection.querySelector('.featured-deals-panel') || featuredSection,
                            start: 'top bottom',
                            end: 'bottom top',
                            scrub: 0.6
                        }
                    }
                );
            }

            if (fFooter) {
                gsap.from(fFooter, {
                    y: 16,
                    opacity: 0,
                    duration: 0.5,
                    ease: 'power2.out',
                    scrollTrigger: {
                        trigger: fFooter,
                        start: 'top 92%',
                        toggleActions: 'play none none reverse'
                    }
                });
            }
        }

        // ============================================================
        // 6. TRUSTED INFRASTRUCTURE (#trust): BG PARALLAX + 3D CARDS
        // ============================================================
        const trustSection = document.getElementById('trust');
        if (trustSection) {
            const trustBg = trustSection.querySelector('.trust-bg-parallax');
            const trustBadge = trustSection.querySelector('.reveal-badge');
            const trustHeading = trustSection.querySelector('.reveal-heading');
            const trustCopy = trustSection.querySelector('.reveal-copy');
            const trustCards = trustSection.querySelectorAll('.trust-card');

            if (trustBg && !isMobile) {
                gsap.fromTo(
                    trustBg,
                    { y: -36 * intensity },
                    {
                        y: 36 * intensity,
                        ease: 'none',
                        scrollTrigger: {
                            trigger: trustSection,
                            start: 'top bottom',
                            end: 'bottom top',
                            scrub: true
                        }
                    }
                );
            }

            const tHeaderTl = gsap.timeline({
                scrollTrigger: {
                    trigger: trustSection,
                    start: 'top 82%',
                    toggleActions: 'play none none reverse'
                }
            });
            if (trustBadge) tHeaderTl.from(trustBadge, { y: 14, opacity: 0, duration: 0.4, ease: 'power2.out' }, 0);
            if (trustHeading) tHeaderTl.from(trustHeading, { y: 26, opacity: 0, duration: 0.55, ease: 'power3.out' }, 0.08);
            if (trustCopy) tHeaderTl.from(trustCopy, { y: 18, opacity: 0, duration: 0.5, ease: 'power2.out' }, 0.16);

            if (trustCards.length) {
                gsap.from(trustCards, {
                    y: isMobile ? 16 : 26,
                    scale: 0.97,
                    opacity: 0,
                    duration: 0.48,
                    stagger: 0.08,
                    ease: 'power2.out',
                    clearProps: 'transform,opacity',
                    scrollTrigger: {
                        trigger: trustSection.querySelector('.trust-cards-grid') || trustSection,
                        start: 'top 92%',
                        toggleActions: 'play none none reverse'
                    }
                });
            }
        }

        // ============================================================
        // 7. TRANSACTION LIFECYCLE (#how-it-works): SCRUBBED TIMELINE
        // ============================================================
        const lifecycleSection = document.getElementById('how-it-works');
        if (lifecycleSection) {
            const lBadge = lifecycleSection.querySelector('.reveal-badge');
            const lHeading = lifecycleSection.querySelector('.reveal-heading');
            const lCopy = lifecycleSection.querySelector('.reveal-copy');
            const lSteps = lifecycleSection.querySelectorAll('.lifecycle-step-card');
            const lNumbers = lifecycleSection.querySelectorAll('.lifecycle-step-num');

            const lHeaderTl = gsap.timeline({
                scrollTrigger: {
                    trigger: lifecycleSection,
                    start: 'top 92%',
                    toggleActions: 'play none none reverse'
                }
            });
            if (lBadge) lHeaderTl.from(lBadge, { y: 10, opacity: 0, duration: 0.35, ease: 'power2.out' }, 0);
            if (lHeading) lHeaderTl.from(lHeading, { y: 16, opacity: 0, duration: 0.4, ease: 'power2.out' }, 0.04);
            if (lCopy) lHeaderTl.from(lCopy, { y: 12, opacity: 0, duration: 0.38, ease: 'power2.out' }, 0.08);

            if (lSteps.length) {
                const stepTl = gsap.timeline({
                    scrollTrigger: {
                        trigger: lifecycleSection.querySelector('.lifecycle-grid') || lifecycleSection,
                        start: 'top 88%',
                        end: 'top 44%',
                        scrub: 0.55
                    }
                });

                stepTl.from(lSteps, {
                    y: 26,
                    scale: 0.94,
                    rotateY: isDesktop ? -8 : 0,
                    transformPerspective: 900,
                    opacity: 0,
                    stagger: 0.09,
                    duration: 0.45,
                    ease: 'power2.out'
                }, 0);

                if (lNumbers.length) {
                    stepTl.from(lNumbers, {
                        scale: 0.72,
                        stagger: 0.09,
                        duration: 0.35,
                        ease: 'back.out(1.6)'
                    }, 0.05);
                }
            }

            const commissionBar = lifecycleSection.querySelector('.commission-snapshot-bar');
            if (commissionBar) {
                gsap.from(commissionBar, {
                    y: 22,
                    scale: 0.98,
                    opacity: 0,
                    duration: 0.5,
                    ease: 'power2.out',
                    clearProps: 'transform,opacity',
                    scrollTrigger: {
                        trigger: commissionBar,
                        start: 'top 92%',
                        toggleActions: 'play none none reverse'
                    }
                });
            }
        }

        // ============================================================
        // 7B. FINAL DRAMATIC CTA (#cinema-final-cta)
        // ============================================================
        const finalCta = document.getElementById('cinema-final-cta');
        if (finalCta) {
            const ctaGlow = finalCta.querySelector('.cinema-final-glow');
            const ctaBadge = finalCta.querySelector('.final-cta-badge');
            const ctaHeading = finalCta.querySelector('.final-cta-heading');
            const ctaCopy = finalCta.querySelector('.final-cta-copy');
            const ctaActions = finalCta.querySelector('.final-cta-actions');

            if (ctaGlow && !isMobile) {
                gsap.fromTo(
                    ctaGlow,
                    { scale: 0.78, opacity: 0.45 },
                    {
                        scale: 1.15,
                        opacity: 0.9,
                        ease: 'none',
                        scrollTrigger: {
                            trigger: finalCta,
                            start: 'top bottom',
                            end: 'bottom top',
                            scrub: 0.6
                        }
                    }
                );
            }

            const ctaTl = gsap.timeline({
                scrollTrigger: {
                    trigger: finalCta,
                    start: 'top 86%',
                    toggleActions: 'play none none reverse'
                }
            });
            if (ctaBadge) ctaTl.from(ctaBadge, { y: 14, opacity: 0, duration: 0.38, ease: 'power2.out' }, 0);
            if (ctaHeading) ctaTl.from(ctaHeading, { y: 28, scale: 0.95, opacity: 0, duration: 0.55, ease: 'power3.out' }, 0.06);
            if (ctaCopy) ctaTl.from(ctaCopy, { y: 18, opacity: 0, duration: 0.45, ease: 'power2.out' }, 0.14);
            if (ctaActions) ctaTl.from(ctaActions, { y: 18, opacity: 0, duration: 0.45, ease: 'power2.out' }, 0.2);
        }

        // ============================================================
        // 8. PRODUCT SHOWCASE / SEARCH PAGE (/search-page)
        // ============================================================
        const marketplaceShell = document.querySelector('.marketplace-shell');
        if (marketplaceShell) {
            const filterCard = marketplaceShell.querySelector('.filter-card');
            const listingHeader = marketplaceShell.querySelector('.listing-header');
            const listingCount = marketplaceShell.querySelector('.listing-count[data-count]');
            const listingCards = marketplaceShell.querySelectorAll('.listing-card');
            const listingMediaImgs = marketplaceShell.querySelectorAll('.listing-media img');
            const emptyState = marketplaceShell.querySelector('.empty-listing-state');
            const searchCatCards = marketplaceShell.querySelectorAll('.category-card');

            if (filterCard && !isMobile) {
                gsap.from(filterCard, {
                    x: -18,
                    opacity: 0,
                    duration: 0.55,
                    ease: 'power3.out',
                    clearProps: 'transform'
                });
            }
            if (listingHeader) {
                gsap.from(listingHeader, {
                    y: 16,
                    opacity: 0,
                    duration: 0.5,
                    ease: 'power3.out'
                });
            }
            if (listingCount) {
                animateCountElement(listingCount);
            }
            if (listingCards.length) {
                gsap.from(listingCards, {
                    y: 28,
                    scale: 0.97,
                    rotateX: isDesktop ? 4 : 0,
                    transformPerspective: 1000,
                    opacity: 0,
                    duration: 0.55,
                    stagger: { amount: 0.45, from: 'start' },
                    ease: 'power3.out',
                    clearProps: 'transform',
                    scrollTrigger: {
                        trigger: marketplaceShell.querySelector('.listing-grid'),
                        start: 'top 86%',
                        toggleActions: 'play none none reverse'
                    }
                });
            }
            if (listingMediaImgs.length && !isMobile) {
                listingMediaImgs.forEach(function (img) {
                    gsap.fromTo(
                        img,
                        { scale: 1.08, yPercent: -3 },
                        {
                            scale: 1.08,
                            yPercent: 3,
                            ease: 'none',
                            scrollTrigger: {
                                trigger: img.closest('.listing-card') || img,
                                start: 'top bottom',
                                end: 'bottom top',
                                scrub: 0.5
                            }
                        }
                    );
                });
            }
            if (emptyState) {
                gsap.from(emptyState, {
                    y: 20,
                    opacity: 0,
                    duration: 0.55,
                    ease: 'power3.out'
                });
            }
            if (searchCatCards.length) {
                gsap.from(searchCatCards, {
                    y: 24,
                    scale: 0.96,
                    opacity: 0,
                    duration: 0.55,
                    stagger: 0.08,
                    ease: 'power3.out',
                    clearProps: 'transform',
                    scrollTrigger: {
                        trigger: marketplaceShell.querySelector('.category-grid'),
                        start: 'top 86%',
                        toggleActions: 'play none none reverse'
                    }
                });
            }
        }

        // ============================================================
        // 9. PRODUCT DETAIL PAGE (/products-page/{id})
        // ============================================================
        const detailShell = document.getElementById('product-detail-shell');
        if (detailShell) {
            const detailHeroImg = detailShell.querySelector('.product-detail-image');
            const detailPanels = detailShell.querySelectorAll('.product-detail-panel');
            if (detailPanels.length) {
                gsap.from(detailPanels, {
                    y: 20,
                    opacity: 0,
                    duration: 0.55,
                    stagger: 0.1,
                    ease: 'power3.out',
                    clearProps: 'transform'
                });
            }
            if (detailHeroImg && !isMobile) {
                gsap.fromTo(
                    detailHeroImg,
                    { scale: 1.04, yPercent: -2 },
                    {
                        scale: 1.04,
                        yPercent: 2,
                        ease: 'none',
                        scrollTrigger: {
                            trigger: detailShell,
                            start: 'top top',
                            end: 'bottom top',
                            scrub: 0.5
                        }
                    }
                );
            }
        }

        // ============================================================
        // 10. GLOBAL FOOTER ENTRANCE + WAVE PARALLAX
        // ============================================================
        const siteFooter = document.getElementById('site-footer');
        if (siteFooter) {
            const waveParallax = siteFooter.querySelector('.footer-wave-parallax');
            const footerCols = siteFooter.querySelectorAll('.footer-reveal-col');
            const footerBottom = siteFooter.querySelector('.footer-bottom-reveal');

            if (waveParallax && !isMobile) {
                gsap.fromTo(
                    waveParallax,
                    { y: 24 * intensity },
                    {
                        y: -18 * intensity,
                        ease: 'none',
                        scrollTrigger: {
                            trigger: siteFooter,
                            start: 'top bottom',
                            end: 'bottom bottom',
                            scrub: true
                        }
                    }
                );
            }

            if (footerCols.length) {
                gsap.from(footerCols, {
                    y: 16,
                    opacity: 0,
                    duration: 0.42,
                    stagger: 0.06,
                    ease: 'power2.out',
                    clearProps: 'transform,opacity',
                    scrollTrigger: {
                        trigger: siteFooter,
                        start: 'top 95%',
                        toggleActions: 'play none none reverse'
                    }
                });
            }

            if (footerBottom) {
                gsap.from(footerBottom, {
                    y: 10,
                    opacity: 0,
                    duration: 0.38,
                    delay: 0.1,
                    ease: 'power2.out',
                    clearProps: 'transform,opacity',
                    scrollTrigger: {
                        trigger: siteFooter,
                        start: 'top 92%',
                        toggleActions: 'play none none reverse'
                    }
                });
            }
        }

        // Refresh ScrollTrigger measurements after fonts/images settle
        if (document.fonts && document.fonts.ready) {
            document.fonts.ready.then(function () {
                ScrollTrigger.refresh();
            });
        }
    }

    mm.add(
        {
            isDesktop: '(min-width: 1024px) and (prefers-reduced-motion: no-preference)',
            isTablet: '(min-width: 640px) and (max-width: 1023px) and (prefers-reduced-motion: no-preference)',
            isMobile: '(max-width: 639px) and (prefers-reduced-motion: no-preference)'
        },
        function (context) {
            const c = context.conditions;
            if (c.isDesktop) {
                document.documentElement.classList.add('db-motion-desktop');
                initMotionProfile('desktop');
                return function () {
                    document.documentElement.classList.remove('db-motion-desktop');
                };
            } else if (c.isTablet) {
                document.documentElement.classList.remove('db-motion-desktop');
                initMotionProfile('tablet');
            } else if (c.isMobile) {
                document.documentElement.classList.remove('db-motion-desktop');
                initMotionProfile('mobile');
            }
        }
    );

    function handleLoadRefresh() {
        ScrollTrigger.refresh();
        // Ensure Tailwind Play CDN injected styles are measured once settled
        window.setTimeout(function () {
            ScrollTrigger.refresh();
        }, 300);
    }

    function cleanupMotion() {
        mm.revert();
        ScrollTrigger.getAll().forEach(function (trigger) {
            trigger.kill();
        });
        window.removeEventListener('load', handleLoadRefresh);
        window.removeEventListener('pagehide', cleanupMotion);
    }

    window.addEventListener('load', handleLoadRefresh, { passive: true });
    window.addEventListener('pagehide', cleanupMotion, { passive: true });
})();
