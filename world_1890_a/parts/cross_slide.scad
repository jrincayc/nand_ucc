use <../lib/features.scad>
$fn = 64;
// x = cross travel, y = along bed, z = up
len = 220; wid = 140; ht = 36;
dt_w = 70; dt_d = 12; dt_ang = 60;
gib_t = 6;                      // gib space on the +y flank
nut_w = 30; nut_d = 10;         // screw and nut channel
spigot_d = 25; spigot_depth = 8;
turret_sq = 90;
nut_pitch = 24;

difference() {
  translate([0,-wid/2,0]) cube([len, wid, ht]);
  translate([-1,0,0]) dovetail_slot(dt_w, dt_d, dt_ang, len+2);
  translate([-1,gib_t,0]) dovetail_slot(dt_w, dt_d, dt_ang, len+2);
  translate([-1,-nut_w/2,dt_d-0.01]) cube([len+2, nut_w, nut_d]);
  hole([len/2,0,ht-spigot_depth], spigot_d, spigot_depth+1);
  for (i=[-1,1], j=[-1,1])                       // turret M8
    hole([len/2+i*turret_sq/2, j*turret_sq/2, ht-18], 6.75, 19);
  for (i=[-1,1]) {                               // feed nut M6, counterbored
    hole([len/2+i*nut_pitch/2+60, 0, 0], 6.5, ht+1);
    hole([len/2+i*nut_pitch/2+60, 0, ht-7], 11, 8);
  }
  for (x=[25:56.67:196])                         // gib screws M5
    hole([x, wid/2, dt_d/2], 4.2, wid/2-dt_w/2-5, [90,0,0]);
  for (j=[-1,1]) {                               // end brackets and wipers M5
    hole([0, j*55, 24], 4.2, 12, [0,90,0]);
    hole([len, j*55, 24], 4.2, 12, [0,-90,0]);
  }
}
