S := $(HOME)/scratch/day04mk
NIL :=
SP := $(NIL) $(NIL)
CM := ,
LINES := $(shell cat)
CAND := 1 2 3 4 5 6 7 8
PAIRS := 1,2,1 2,3,1 3,4,1 4,5,1 5,6,1 6,7,1 7,8,1 1,3,2 2,4,2 3,5,2 4,6,2 5,7,2 6,8,2 1,4,3 2,5,3 3,6,3 4,7,3 5,8,3 1,5,4 2,6,4 3,7,4 4,8,4 1,6,5 2,7,5 3,8,5 1,7,6 2,8,6 1,8,7
DIV_1:=1
DIV_2:=1 2
DIV_3:=1 3
DIV_4:=1 2 4
DIV_5:=1 5
DIV_6:=1 2 3 6
DIV_7:=1 7
DIV_8:=1 2 4 8
U_1:=x
U_2:=x x
U_3:=x x x
U_4:=x x x x
U_5:=x x x x x
U_6:=x x x x x x
U_7:=x x x x x x x
U_8:=x x x x x x x x
chars = $(strip $(subst v,v ,$(subst b,b ,$(subst g,g ,$(subst y,y ,$(subst o,o ,$(subst r,r ,$(subst ?,? ,$(1)))))))))
cf3 = $(if $(filter r o y g b v,$(word $(word 1,$(2)),$(1))),$(if $(filter r o y g b v,$(word $(word 2,$(2)),$(1))),$(if $(filter $(word $(word 1,$(2)),$(1)),$(word $(word 2,$(2)),$(1))),,$(word 3,$(2)))))
badk = $(foreach p,$(PAIRS),$(foreach d,$(call cf3,$(C),$(subst $(CM),$(SP),$(p))),$(DIV_$(d))))
lans = $(firstword $(filter-out $(badk),$(CAND)))
LAUX := $(foreach L,$(LINES),$(eval C := $(call chars,$(L)))$(call lans))
ANS1 := $(words $(foreach a,$(LAUX),$(U_$(a))))
BIG := $(strip $(subst $(SP),,$(LINES)))
MAXP := 2048
KBIG := $(shell seq 1 $(MAXP))
define PROBESRC
#!/bin/sh
k=$$1
[ -f $(S)/ans ] && exit 0
awk -v k=$$k '{ s = $$0; n = length(s)
  for (r = 0; r < k; r++) { c = ""
    for (i = r; i < n; i += k) { ch = substr(s, i + 1, 1)
      if (ch == "?") continue
      if (c == "") c = ch
      else if (c != ch) exit 1 } }
  exit 0 }' $(S)/big.txt && echo $$k > $(S)/ans
exit 0
endef
$(shell mkdir -p $(S) && rm -f $(S)/ans)
$(file > $(S)/probe.sh,$(PROBESRC))
$(file > $(S)/big.txt,$(BIG))
.PHONY: run huge $(KBIG:%=p-%)
run: $(KBIG:%=p-%) huge
	@echo $(ANS1)
	@cat $(S)/ans
$(KBIG:%=p-%): p-%:
	@sh $(S)/probe.sh $*
huge:
	@if [ ! -f $(S)/ans ]; then awk '{ n=length($$0); for(k=$(MAXP)+1;k<=n;k++){ ok=1; for(r=0;r<k&&ok;r++){c="";for(i=r;i<n;i+=k){ch=substr($$0,i+1,1);if(ch=="?")continue;if(c=="")c=ch;else if(c!=ch){ok=0;break}}} if(ok){print k > "$(S)/ans"; exit}}}' $(S)/big.txt; fi
