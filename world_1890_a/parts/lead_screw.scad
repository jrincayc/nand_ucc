use <../lib/features.scad>
$fn = 48;
pitch = 4; major = 20; depth = 2.25;
head_l = 40; head_d = 15;     // drive-end journal
thread_l = 520;
tail_l = 60; tail_d = 15;     // tail journal
detail = 12;                  // points per turn; rendering only

cylinder(d=head_d, h=head_l+0.01);
translate([0,0,head_l]) trap_thread(major, pitch, depth, thread_l, detail);
translate([0,0,head_l+thread_l-0.01]) difference() {
  cylinder(d=tail_d, h=tail_l);
  translate([tail_d/2-2,-2.5,20]) cube([3,5,25]);  // handwheel / encoder key
}
