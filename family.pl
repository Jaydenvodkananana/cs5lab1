% Гэр бүлийн мэдлэгийн сан — Лаборатори 4
% Эрэгтэй, эмэгтэй хүмүүс
male(bataa).
male(bold).
male(tomor).
male(dorj).
male(zolboo).
male(munkh).
male(bat).
male(temuulen).
female(saraa).
female(oyuna).
female(tsetseg).
female(ganaa).
female(anar).
female(naraa).
female(enkhee).
% Эцэг эхийн баримтууд
parent(bataa,bold).
parent(bataa,oyuna).
parent(bataa,tomor).
parent(saraa,bold).
parent(saraa,oyuna).
parent(saraa,tomor).
parent(bold,anar).
parent(bold,zolboo).
parent(tsetseg,anar).
parent(tsetseg,zolboo).
parent(dorj,munkh).
parent(dorj,naraa).
parent(oyuna,munkh).
parent(oyuna,naraa).
parent(tomor,enkhee).
parent(ganaa,enkhee).
parent(bat,temuulen).
parent(anar,temuulen).
% Эцэг, эх, хүү, охин
father(X,Y) :- parent(X,Y), male(X).
mother(X,Y) :- parent(X,Y), female(X).
son(X,Y) :- parent(Y,X), male(X).
daughter(X,Y) :- parent(Y,X), female(X).
% Хүн
person(X) :- male(X).
person(X) :- female(X).
% Өвөө эмээ, ах дүү
grandparent(X,Y) :- parent(X,Z), parent(Z,Y).
sibling(X,Y) :- parent(Z,X), parent(Z,Y), X \= Y.
% Ах дүү, авга, үеэл
brother(X,Y) :- sibling(X,Y), male(X).
sister(X,Y) :- sibling(X,Y), female(X).
uncle(X,Y) :- brother(X,Z), parent(Z,Y).
aunt(X,Y) :- sister(X,Z), parent(Z,Y).
cousin(X,Y) :- parent(P,X), parent(Q,Y), sibling(P,Q).
% Өвөг дээдэс, үр удам
ancestor(X,Y) :- parent(X,Y).
ancestor(X,Y) :- parent(X,Z), ancestor(Z,Y).
descendant(X,Y) :- ancestor(Y,X).
% Хүүхэдтэй ба хүүхэдгүй
has_child(X) :- parent(X,_).
childless(X) :- person(X), \+ has_child(X).
% Элэнц өвөө эмээ
great_grandparent(X,Y) :- parent(X,Z), grandparent(Z,Y).
% Нөхөр эхнэр ба хуримын ураг
spouse(X,Y) :- parent(X,Z), parent(Y,Z), X \= Y.
uncle_in_law(X,Y) :- spouse(X,Z), aunt(Z,Y).
aunt_in_law(X,Y) :- spouse(X,Z), uncle(Z,Y).

