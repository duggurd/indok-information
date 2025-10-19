// Mobile enhancements for INDØK study plan website
document.addEventListener('DOMContentLoaded', function() {
    
    // Enhanced table scrolling indicators for mobile
    function addScrollIndicators() {
        const tables = document.querySelectorAll('.courses-table');
        
        tables.forEach(table => {
            // Check if already wrapped to avoid duplicates
            if (table.parentNode.classList.contains('table-scroll-wrapper')) {
                return;
            }
            
            const wrapper = document.createElement('div');
            wrapper.className = 'table-scroll-wrapper';
            
            const scrollIndicator = document.createElement('div');
            scrollIndicator.className = 'scroll-indicator';
            scrollIndicator.innerHTML = '← Scroll for more →';
            
            table.parentNode.insertBefore(wrapper, table);
            wrapper.appendChild(table);
            wrapper.appendChild(scrollIndicator);
            
            // Show/hide scroll indicator based on scroll position
            table.addEventListener('scroll', function() {
                const isScrollable = table.scrollWidth > table.clientWidth;
                const isAtEnd = table.scrollLeft >= (table.scrollWidth - table.clientWidth - 5);
                const isAtStart = table.scrollLeft <= 5;
                
                if (!isScrollable) {
                    scrollIndicator.style.display = 'none';
                } else if (isAtEnd) {
                    scrollIndicator.textContent = '← Scroll back';
                    scrollIndicator.style.display = 'block';
                } else if (isAtStart) {
                    scrollIndicator.textContent = 'Scroll for more →';
                    scrollIndicator.style.display = 'block';
                } else {
                    scrollIndicator.textContent = '← Scroll →';
                    scrollIndicator.style.display = 'block';
                }
            });
            
            // Initial check
            setTimeout(() => {
                const isScrollable = table.scrollWidth > table.clientWidth;
                scrollIndicator.style.display = isScrollable ? 'block' : 'none';
            }, 100);
        });
    }
    
    // Improved touch scrolling for tables
    function enhanceTableScrolling() {
        const tables = document.querySelectorAll('.courses-table table');
        
        tables.forEach(table => {
            let isScrolling = false;
            let startX;
            let scrollLeft;
            
            table.addEventListener('touchstart', function(e) {
                isScrolling = false;
                startX = e.touches[0].pageX - table.offsetLeft;
                scrollLeft = table.scrollLeft;
            }, { passive: true });
            
            table.addEventListener('touchmove', function(e) {
                if (!startX) return;
                
                const x = e.touches[0].pageX - table.offsetLeft;
                const walk = (x - startX) * 2;
                
                if (Math.abs(walk) > 10) {
                    isScrolling = true;
                    table.scrollLeft = scrollLeft - walk;
                }
            }, { passive: true });
            
            table.addEventListener('touchend', function() {
                setTimeout(() => {
                    isScrolling = false;
                }, 100);
            }, { passive: true });
        });
    }
    
    // Enhanced course details toggle for mobile
    function enhanceCourseDetailsToggle() {
        window.toggleDetails = function(row) {
            const detailsRow = row.nextElementSibling;
            const isExpanded = row.classList.contains('expanded');
            
            // Close all other expanded rows first (accordion behavior on mobile)
            if (window.innerWidth <= 768) {
                const allExpandedRows = document.querySelectorAll('.course-row.expanded');
                allExpandedRows.forEach(expandedRow => {
                    if (expandedRow !== row) {
                        expandedRow.classList.remove('expanded');
                        const expandedDetailsRow = expandedRow.nextElementSibling;
                        if (expandedDetailsRow && expandedDetailsRow.classList.contains('course-details')) {
                            expandedDetailsRow.style.display = 'none';
                        }
                    }
                });
            }
            
            if (isExpanded) {
                row.classList.remove('expanded');
                detailsRow.style.display = 'none';
            } else {
                row.classList.add('expanded');
                detailsRow.style.display = 'table-row';
                
                // Smooth scroll to the expanded row on mobile
                if (window.innerWidth <= 768) {
                    setTimeout(() => {
                        row.scrollIntoView({ 
                            behavior: 'smooth', 
                            block: 'nearest' 
                        });
                    }, 100);
                }
            }
        };
    }
    
    // Add visual feedback for touch interactions
    function addTouchFeedback() {
        const touchElements = document.querySelectorAll('.direction-card-link, .course-row.expandable, .back-link');
        
        touchElements.forEach(element => {
            element.addEventListener('touchstart', function() {
                this.classList.add('touch-active');
            }, { passive: true });
            
            element.addEventListener('touchend', function() {
                setTimeout(() => {
                    this.classList.remove('touch-active');
                }, 150);
            }, { passive: true });
            
            element.addEventListener('touchcancel', function() {
                this.classList.remove('touch-active');
            }, { passive: true });
        });
    }
    
    // Optimize viewport for mobile
    function optimizeViewport() {
        // Prevent zoom on input focus (if any inputs exist)
        const inputs = document.querySelectorAll('input, select, textarea');
        inputs.forEach(input => {
            input.addEventListener('focus', function() {
                const viewport = document.querySelector('meta[name="viewport"]');
                if (viewport) {
                    viewport.content = 'width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no';
                }
            });
            
            input.addEventListener('blur', function() {
                const viewport = document.querySelector('meta[name="viewport"]');
                if (viewport) {
                    viewport.content = 'width=device-width, initial-scale=1.0';
                }
            });
        });
    }
    
    // Add swipe gesture for navigation (if applicable) - more selective
    function addSwipeNavigation() {
        let startX, startY, distX, distY, startTime;
        const threshold = 120; // minimum distance for swipe
        const maxTime = 300; // maximum time for swipe (ms)
        const minVelocity = 0.5; // minimum velocity (pixels per ms)
        
        document.addEventListener('touchstart', function(e) {
            // Only enable swipe if not touching a scrollable element
            const target = e.target;
            const isScrollable = target.closest('.courses-table') || 
                                target.closest('table') || 
                                target.closest('.table-scroll-wrapper');
            
            if (isScrollable) return;
            
            const touch = e.touches[0];
            startX = touch.pageX;
            startY = touch.pageY;
            startTime = Date.now();
        }, { passive: true });
        
        document.addEventListener('touchend', function(e) {
            if (!startX || !startY || !startTime) return;
            
            const touch = e.changedTouches[0];
            distX = touch.pageX - startX;
            distY = touch.pageY - startY;
            const endTime = Date.now();
            const timeDiff = endTime - startTime;
            const velocity = Math.abs(distX) / timeDiff;
            
            // More strict conditions for swipe navigation
            const isHorizontalSwipe = Math.abs(distX) > Math.abs(distY) * 2;
            const isRightSwipe = distX > 0;
            const isFastEnough = velocity > minVelocity;
            const isLongEnough = Math.abs(distX) > threshold;
            const isQuickEnough = timeDiff < maxTime;
            const isFromLeftEdge = startX < 50; // Only from left edge of screen
            
            // Only trigger navigation if ALL conditions are met
            if (isHorizontalSwipe && isRightSwipe && isFastEnough && 
                isLongEnough && isQuickEnough && isFromLeftEdge &&
                window.location.pathname !== '/index.html' && 
                window.location.pathname !== '/') {
                
                const backLink = document.querySelector('.back-link');
                if (backLink) {
                    backLink.click();
                }
            }
            
            startX = startY = startTime = null;
        }, { passive: true });
    }
    
    // Initialize all mobile enhancements
    let enhancementsInitialized = false;
    
    function initMobileEnhancements() {
        // Only add these enhancements on mobile devices
        if (window.innerWidth <= 768 || 'ontouchstart' in window) {
            if (!enhancementsInitialized) {
                addScrollIndicators();
                enhanceTableScrolling();
                addTouchFeedback();
                addSwipeNavigation();
                enhancementsInitialized = true;
            }
        }
        
        enhanceCourseDetailsToggle();
        optimizeViewport();
    }
    
    // Run enhancements
    initMobileEnhancements();
    
    // Re-run on window resize (but don't re-add scroll indicators)
    let resizeTimeout;
    window.addEventListener('resize', function() {
        clearTimeout(resizeTimeout);
        resizeTimeout = setTimeout(() => {
            // Only re-initialize course details toggle and viewport
            enhanceCourseDetailsToggle();
            optimizeViewport();
        }, 250);
    });
});

