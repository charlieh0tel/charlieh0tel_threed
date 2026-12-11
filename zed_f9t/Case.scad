inside_width = 45;
inside_length = 70;
inside_height = 12.5;
//Wall thickness
thickness = 2;    
//Fillet radius. This should not be larger than thickness.
radius = 1;                     
//Diameter of the holes that screws thread into. 
screw_dia = 3;                  
//Diameter of the holes on the lid (should be larger than the diameter of your screws)
screw_loose_dia = 3.2;
//Only use this if the lip on your lid is detached from the lid! This is a hack to work around odd union() behaviour.
extra_lid_thickness = 0;        //Extra lid thickness above thickness. 
                                //You may want to tweak this to account for large chamfer radius.

outside_width = inside_width + thickness * 2;
outside_length = inside_length + thickness * 2;
od = screw_dia * 2.5;

outside_box_length_mm =outside_width;
outside_box_width_mm =outside_length;
outside_Box_height_mm = inside_height - thickness * 2;
inside_box_length_mm =inside_width;
inside_box_width_mm = inside_length;
inside_Box_height_mm = inside_height;
oversize =0.25;//this is wiggle room it oversizes entire box for room to fit electronics in

pins_raise_offset=1.2;//this is how many mm to raise pins if sink through bottom;
print=0 ;//0=both, 1=box, 2=lid
overlay=0;//if one then shows invisible other side.

mount1_position_mm_x = 5;
mount1_position_mm_y =18;


mount2_position_mm_x = mount1_position_mm_x;
mount2_position_mm_y = mount1_position_mm_y + 38.1 ;


mount3_position_mm_x = mount1_position_mm_x + 38.1 ;
mount3_position_mm_y = mount1_position_mm_y;


mount4_position_mm_x = mount1_position_mm_x + 38.1;
mount4_position_mm_y = mount2_position_mm_y;


module mount(x,y){
difference(){
translate([x,y,thickness+1])
cylinder(r1=6/2,r2=6/2,h=6 ,center=true,$fn=40);
translate([x,y,thickness+1])
cylinder(r1=2.5/2,r2=2.5/2,h=6 ,center=true,$fn=40);
}
}


module box_screw(id, od, height){
    difference(){
        union(){
            cylinder(d=od, h=height, $fs=0.2);
            translate([-od/2, -od/2, 0])
                cube([od/2,od,height], false);
            translate([-od/2, -od/2, 0])
                cube([od,od/2,height], false);
        }
        cylinder(d=id, h=height, $fn=6);
    }
}

module rounded_box(x,y,z,r){
    translate([r,r,r])
    minkowski(){
        cube([x-r*2,y-r*2,z-r*2]);
        sphere(r=r, $fs=0.1);
    }
}

module hole (x, y, d) {
     cylinder(h = thickness * 4, d = d, center=true, $fs=0.2);
}

module main_box(){

    difference(){
        difference(){
            rounded_box(outside_width, outside_length, inside_height + thickness + 2, radius);
            translate([0,0,inside_height + thickness])
            cube([outside_width, outside_length, inside_height + thickness * 2]);
        }
        translate([thickness, thickness, thickness])
        cube([inside_width, inside_length, inside_height + thickness]);

      // SMA Holes
      h_start = mount3_position_mm_y - 1;
      h_space = 10.16;
      translate([50, h_start + h_space, 8.7])
          rotate([0,90,0])
              cylinder(h = thickness * 8, d = 8.5, center=true, $fs=0.2);
        
      translate([50, h_start + h_space * 2 , 8.7])
          rotate([0,90,0])
              cylinder(h = thickness * 8, d = 8.5, center=true, $fs=0.2);
        
      translate([50, h_start + h_space * 3, 8.7])
          rotate([0,90,0])
              cylinder(h = thickness * 8, d = 8.5, center=true, $fs=0.2);
        
        
      // USB Slot
      translate([-4, 22.6, 6.5])
          rotate([0,0,0])
              cube([8,11.2,5]);
               
        
    od = screw_dia * 2.5;        
    }
    

    
    translate([od/2+thickness,od/2+thickness, 0])
        box_screw(screw_dia, od, inside_height);
    
    translate([thickness+inside_width-od/2, od/2+thickness, 0])
        rotate([0,0,90])
            box_screw(screw_dia, od, inside_height);
    
    translate([thickness+inside_width-od/2, -od/2+thickness+inside_length, 0])
        rotate([0,0,180])
            box_screw(screw_dia, od, inside_height);
    
    translate([od/2 + thickness, -od/2+thickness+inside_length, 0])
        rotate([0,0,270])
            box_screw(screw_dia, od, inside_height);

    mount(mount1_position_mm_x,mount1_position_mm_y );
    mount(mount2_position_mm_x,mount2_position_mm_y );
    mount(mount3_position_mm_x,mount3_position_mm_y );
    mount(mount4_position_mm_x,mount4_position_mm_y );
    

    
}

module lid(){
    difference(){
        union(){
        //Lid.
        difference(){
            rounded_box(outside_width, outside_length, thickness * 4, radius);
            translate([0,0, thickness + extra_lid_thickness])
                cube([outside_width, outside_length, inside_height + thickness * 4]);
        }
        //Lip
        lip_tol = 0.5;
        lip_width = inside_width - lip_tol;
        lip_length = inside_length - lip_tol;
        translate([(outside_width - lip_width)/2,(outside_length - lip_length)/2, thickness * 0.99])
            difference(){
                cube([lip_width, lip_length, thickness]);
                translate([thickness, thickness, 0])
                    cube([lip_width-thickness*2, lip_length-thickness*2, thickness]);
        }
        
        intersection(){
            union(){
            translate([od/2 + thickness, od/2 + thickness, thickness])
                box_screw(screw_dia, od, thickness);
            translate([inside_width - od/2 + thickness, od/2 + thickness, thickness])
                rotate([0,0,90])
                    box_screw(screw_dia, od, thickness);
            translate([inside_width - od/2 + thickness, inside_length - od/2 + thickness, thickness])
                rotate([0,0,180])
                    box_screw(screw_dia, od, thickness);
            translate([od/2 + thickness, inside_length - od/2 + thickness, thickness])
                rotate([0,0,270])
                    box_screw(screw_dia, od, thickness);
            }
            translate([thickness + lip_tol, thickness + lip_tol, 0])
            cube([lip_width-lip_tol,lip_length-lip_tol, 200]);
        }

        }
        
        union(){
            translate([od/2 + thickness, od/2 + thickness, thickness])
                cylinder(h = thickness * 4, d = screw_loose_dia, center=true, $fs=0.2);
            translate([inside_width - od/2 + thickness, od/2 + thickness, thickness])
                cylinder(h = thickness * 4, d = screw_loose_dia, center=true, $fs=0.2);
            translate([inside_width - od/2 + thickness, inside_length - od/2 + thickness, thickness])
                cylinder(h = thickness * 4, d = screw_loose_dia, center=true, $fs=0.2);
            translate([od/2 + thickness, inside_length - od/2 + thickness, thickness])
                cylinder(h = thickness * 4, d = screw_loose_dia, center=true, $fs=0.2);
        }
    }
}

main_box();

translate([-outside_width-2,0,0])
 lid();


