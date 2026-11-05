; light_already_on.pddl - Step 1: goal is already true
(define (problem light-already-on)
  (:domain light)
  (:objects lamp)
  (:init (on lamp))
  (:goal (and (on lamp)))
)
