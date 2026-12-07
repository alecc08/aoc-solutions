; Advent of Code 2026 - day 7 (Guile Scheme): the location instructions are a linear
; system (at = value, from = difference, between = 2Z-X-Y = 0); solve each target by
; sparse exact-rational Gaussian elimination over its connected component, Scheme's
; exact rationals doing the arithmetic. srfi-69 hash tables misbehave in this Guile
; build, so the name/adjacency/pivot maps are association lists.
; Constraint: srfi-1/13 + rnrs io ports only; exact integers; association lists
(use-modules (srfi srfi-1) (srfi srfi-13) (rnrs io ports))

(define-syntax push!
  (syntax-rules () ((push! item place) (set! place (cons item place)))))

(define (read-lines)
  (string-split (get-string-all (current-input-port)) #\newline))

(define names '())
(define adj '())
(define nc 0)
(define eqs '())

(define (idx n)
  (let ((v (assoc n names)))
    (if v (cdr v)
        (let ((i nc))
          (set! names (cons (cons n i) names))
          (set! nc (+ nc 1))
          i))))

(define (neighbors v)
  (let ((e (assv v adj)))
    (if e (cdr e) '())))

(define (edge a b)
  (set! adj (cons (cons a (cons b (neighbors a))) adj))
  (set! adj (cons (cons b (cons a (neighbors b))) adj)))

(define (parse-line line)
  (let ((t (string-tokenize line)))
    (when (>= (length t) 3)
      (let ((a (idx (list-ref t 0))))
        (cond
         ((string=? (list-ref t 2) "at")
          (let ((c (string-split (list-ref t 3) #\,)))
            (push! (cons (list (cons a 1))
                         (cons (string->number (car c)) (string->number (cadr c)))) eqs)))
         ((string=? (list-ref t 2) "between")
          (let ((b (idx (list-ref t 3))) (c (idx (list-ref t 5))))
            (push! (cons (list (cons a 2) (cons b -1) (cons c -1)) (cons 0 0)) eqs)
            (edge a b) (edge a c) (edge b c)))
         (else
          (let ((c (string-split (list-ref t 2) #\,)))
            (let ((b (idx (list-ref t 4))))
              (push! (cons (list (cons a 1) (cons b -1))
                           (cons (string->number (car c)) (string->number (cadr c)))) eqs)
              (edge a b)))))))))

(for-each parse-line (read-lines))

; row = alist of (var . coef); rhs = (rx . ry). rp removes zero coefficients.
(define (del1 p row)
  (filter (lambda (q) (not (eqv? q p))) row))

(define (rp row v c)
  (let ((p (assv v row)))
    (cond ((zero? c) (if p (del1 p row) row))
          (p (map (lambda (q) (if (eqv? q p) (cons v c) q)) row))
          (else (append row (list (cons v c)))))))

(define (reduce row rhs pivots)
  (let loop ((row row) (rhs rhs))
    (let ((hit (find (lambda (t) (assv (car t) pivots)) row)))
      (if (not hit)
          (cons row rhs)
          (let* ((pv (car hit)) (c (cdr hit))
                 (pr (cdr (assv pv pivots))) (pt (car pr)) (ph (cdr pr)))
            (loop (fold (lambda (t r)
                         (let ((entry (assv (car t) r)))
                           (rp r (car t) (- (if entry (cdr entry) 0) (* c (cdr t))))))
                        row pt)
                  (cons (- (car rhs) (* c (car ph)))
                        (- (cdr rhs) (* c (cdr ph))))))))))

(define (bfs start)
  (let loop ((seen (list start)) (q (list start)))
    (if (null? q)
        seen
        (let* ((u (car q))
               (nb (filter (lambda (v) (not (memv v seen))) (neighbors u))))
          (loop (append seen nb) (append (cdr q) nb))))))

(define (solve target)
  (let ((e (assoc target names)))
    (if (not e)
        "0,0"
        (let* ((ti (cdr e))
               (comp (bfs ti))
               (pivots '()))
          (let loop ((eqs eqs))
            (cond
             ((null? eqs) "0,0")
             (else
              (let ((terms (car (car eqs))) (rhs (cdr (car eqs))))
                (if (find (lambda (t) (memv (car t) comp)) terms)
                    (let ((red (reduce terms rhs pivots)))
                      (let ((row (car red)) (rh (cdr red)))
                        (cond
                         ((null? row) (loop (cdr eqs)))
                         (else
                          (let* ((nt (find (lambda (t) (not (= (car t) ti))) row))
                                 (pvt (if nt (car nt) (car (car row))))
                                 (inv (/ 1 (cdr (assv pvt row))))
                                 (row2 (map (lambda (t) (cons (car t) (* (cdr t) inv))) row))
                                 (rh2 (cons (* (car rh) inv) (* (cdr rh) inv))))
                            (if (= pvt ti)
                                (format #f "~a,~a" (car rh2) (cdr rh2))
                                (begin
                                  (set! pivots (cons (cons pvt (cons row2 rh2)) pivots))
                                  (loop (cdr eqs)))))))))
                    (loop (cdr eqs)))))))))))

(display (solve "SHOVEL"))
(newline)
(display (solve "X"))
(newline)
