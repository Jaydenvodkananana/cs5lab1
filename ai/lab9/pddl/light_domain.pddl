; light_domain.pddl - Lab 9 PDDL task
(define (domain light)
  (:requirements :strips)
  (:predicates (on ?l) (off ?l))
  (:action turn-on
    :parameters (?l)
    :precondition (and (off ?l))
    :effect (and (on ?l) (not (off ?l))))
)
