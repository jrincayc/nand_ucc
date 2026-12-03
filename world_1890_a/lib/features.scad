// Shared feature library. Units mm. Turned parts lie along +z.
eps = 0.01;
$fn = 96;

// segs = [[diameter, length], ...] stacked from z=0
module turned(segs, i=0, z=0) {
  if (i < len(segs)) {
    translate([0,0,z]) cylinder(d=segs[i][0], h=segs[i][1]+eps);
    turned(segs, i+1, z+segs[i][1]);
  }
}
module bore(d, l, z=0) { translate([0,0,z-eps]) cylinder(d=d, h=l+2*eps); }
// chamfer on an outer edge of diameter d at height z; up=1 for the top end
module chamfer(d, c, z, up=0) {
  translate([0,0,z]) mirror([0,0,up]) rotate_extrude()
    polygon([[d/2-c,-eps],[d/2+eps,-eps],[d/2+eps,c]]);
}
// external keyseat on a shaft of diameter d, pointing +x
module keyseat(d, w, depth, z, l) {
  translate([d/2-depth, -w/2, z]) cube([depth+1, w, l]);
}
// n holes on a pitch circle, drilled along +z
module pcd_holes(n, pcd, d, depth, z, a0=0) {
  for (i=[0:n-1]) rotate([0,0,a0+i*360/n])
    translate([pcd/2,0,z-eps]) cylinder(d=d, h=depth+eps);
}
module hole(p, d, depth, dir=[0,0,0]) {
  translate(p) rotate(dir) translate([0,0,-eps]) cylinder(d=d, h=depth+eps);
}
function tap_drill(d, p) = d - p;

// Trapezoidal 30 degree external thread, single start, right hand.
// u = axial position within one pitch, 0..1; returns radius.
function trap_r(u, d, p, h) =
  let(half_top = 0.183, flank = h*tan(15)/p, x = abs(u-0.5))
  x <= half_top ? d/2 :
  x >= half_top+flank ? d/2-h :
  d/2 - h*(x-half_top)/flank;
module trap_thread(d, p, h, l, n=48) {
  linear_extrude(height=l, twist=-360*l/p, slices=ceil(n*l/p), convexity=10)
    polygon([for (i=[0:n-1]) let(a=360*i/n, r=trap_r(i/n,d,p,h)) [r*cos(a), r*sin(a)]]);
}
// female dovetail section opening toward -z, running along x
module dovetail_slot(w, depth, ang, l) {
  s = depth/tan(ang);
  rotate([90,0,90]) linear_extrude(height=l)
    polygon([[-w/2,-eps],[w/2,-eps],[w/2+s,depth],[-w/2-s,depth]]);
}
