; hanoi_domain.pddl - Lab 9 PDDL task
(define (domain hanoi)
  (:requirements :strips :typing)
  (:types place - object peg disk - place)
  (:predicates
    (on ?d - disk ?x - place)
    (clear ?x - place)
    (smaller ?x - place ?d - disk))
  (:action move
    :parameters (?d - disk ?from - place ?to - place)
    :precondition (and (on ?d ?from) (clear ?d) (clear ?to) (smaller ?to ?d))
    :effect (and (on ?d ?to) (clear ?from) (not (on ?d ?from)) (not (clear ?to))))
)
