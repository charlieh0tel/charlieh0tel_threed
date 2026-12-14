# BNC bulkhead plates: {3/8-32, 1/2-28} x {single D, double D}, DXF + PDF drawing.
# Requires uv.  Override spacing with:  make PITCH=20

PITCH  ?= 17
SCRIPT := ./bnc_plate.py

VARIANTS := 3-8-32_D 3-8-32_DD 1-2-28_D 1-2-28_DD
STEMS    := $(foreach v,$(VARIANTS),bnc_plate_$(v)_p$(PITCH))
OUTPUTS  := $(addsuffix .dxf,$(STEMS)) $(addsuffix .pdf,$(STEMS))

# bnc_plate_<a>-<b>-<pitch>_<style>_p<N>  ->  --thread <a>/<b>-<pitch> --style <style>
thread = $(word 1,$(subst -, ,$(1)))/$(word 2,$(subst -, ,$(1)))-$(word 3,$(subst -, ,$(1)))
lower  = $(subst D,d,$(1))

.PHONY: all clean
all: $(OUTPUTS)

# One recipe writes both files; the .pdf depends on the .dxf.
bnc_plate_%_p$(PITCH).dxf: $(SCRIPT)
	$(SCRIPT) --thread $(call thread,$(word 1,$(subst _, ,$*))) \
	  --style $(call lower,$(word 2,$(subst _, ,$*))) --pitch $(PITCH) --drawing \
	  -o $(basename $@)

bnc_plate_%_p$(PITCH).pdf: bnc_plate_%_p$(PITCH).dxf
	@test -f $@

clean:
	rm -f bnc_plate_*.dxf bnc_plate_*.pdf
