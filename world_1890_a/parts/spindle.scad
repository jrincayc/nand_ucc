use <../lib/features.scad>
$fn = 96;
bore_d = 26;
register_d = 55; register_l = 8;
flange_d = 90;   flange_l = 16;
front_d = 45;    front_l = 70;
mid_d = 42;      mid_l = 120;
rear_d = 40;     rear_l = 50;
nut_d = 39;      nut_l = 18;
gear_d = 35;     gear_l = 30;
end_d = 33;      end_l = 12;
z_mid = register_l+flange_l+front_l;
z_gear = z_mid+mid_l+rear_l+nut_l;
total = z_gear+gear_l+end_l;

difference() {
  turned([[register_d,register_l],[flange_d,flange_l],[front_d,front_l],
    [mid_d,mid_l],[rear_d,rear_l],[nut_d,nut_l],[gear_d,gear_l],[end_d,end_l]]);
  bore(bore_d, total);
  chamfer(register_d, 1, 0);
  chamfer(end_d, 1, total, 1);
  keyseat(mid_d, 8, 3, z_mid+40, 50);         // drive pulley
  keyseat(gear_d, 5, 2, z_gear+3, 24);        // change gear
  pcd_holes(3, 72, 6.75, flange_l, register_l);  // M8 chuck screws, tap drill
  translate([flange_d/2-4, -3, register_l]) cube([5, 6, flange_l]); // index notch
}
// Threads M39x1.5 (z nut seat) and M33x1.5 (end) are cut per the specification.
