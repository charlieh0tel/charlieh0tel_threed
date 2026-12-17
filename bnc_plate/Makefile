# BNC bulkhead plates: {3/8-32, 1/2-28} x {single D, double D}, DXF + PDF drawing.
# Requires uv.  Override spacing with:  make PITCH=20
# The script names the outputs, including overall plate size.

PITCH  ?= 17
SCRIPT := ./bnc_plate.py

VARIANTS := 3-8-32_D 3-8-32_DD 1-2-28_D 1-2-28_DD

# <a>-<b>-<tpi>_<style>  ->  --thread <a>/<b>-<tpi> --style <style>
thread = $(word 1,$(subst -, ,$(1)))/$(word 2,$(subst -, ,$(1)))-$(word 3,$(subst -, ,$(1)))
lower  = $(subst D,d,$(1))

.PHONY: all clean $(VARIANTS)
all: $(VARIANTS)

$(VARIANTS):
	$(SCRIPT) --thread $(call thread,$(word 1,$(subst _, ,$@))) \
	  --style $(call lower,$(word 2,$(subst _, ,$@))) --pitch $(PITCH) --drawing

clean:
	rm -f bnc_plate_*.dxf bnc_plate_*.pdf
