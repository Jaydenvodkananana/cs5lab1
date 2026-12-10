; light_problem.pddl - Lab 9 PDDL task
(define (problem light-1)
  (:domain light)
  (:objects lamp)
  (:init (off lamp))
  (:goal (and (on lamp)))
)
