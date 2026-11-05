; p02.pddl - Lab 9 PDDL task
(define (problem p02)
  (:domain blocksworld)
  (:objects a b c - block)
  (:init (on c a) (ontable a) (ontable b) (clear b) (clear c) (handempty))
  (:goal (and (on a b) (on b c)))
)
