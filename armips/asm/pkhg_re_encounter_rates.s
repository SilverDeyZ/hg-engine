.nds
.thumb

// pkHG-Re encounter slot weights, following Drayano’s Aurora Crystal distribution.
// https://github.com/Drayano60/hg-engine/blob/7137239f30d10a946ea98ccc2d39aea400a7703a/armips/asm/custom/encounter_rates.s
// r0 is the uniform roll 0..99; thresholds are cumulative.
.open "base/overlay/overlay_0002.bin", 0x02245B80

// Walking: 8 x 10%, 4 x 5%
.org 0x022476A0
    cmp r0, #10
.org 0x022476AA
    cmp r0, #20
.org 0x022476B2
    cmp r0, #20
.org 0x022476B6
    cmp r0, #30
.org 0x022476BE
    cmp r0, #30
.org 0x022476C2
    cmp r0, #40
.org 0x022476CA
    cmp r0, #40
.org 0x022476CE
    cmp r0, #50
.org 0x022476D6
    cmp r0, #50
.org 0x022476DA
    cmp r0, #60
.org 0x022476E2
    cmp r0, #60
.org 0x022476E6
    cmp r0, #70
.org 0x022476EE
    cmp r0, #70
.org 0x022476F2
    cmp r0, #80
.org 0x022476FA
    cmp r0, #80
.org 0x022476FE
    cmp r0, #85
.org 0x02247706
    cmp r0, #85
.org 0x0224770A
    cmp r0, #90
.org 0x02247712
    cmp r0, #95
.org 0x02247714
    bhs 0x0224771A

// Surfing: 40/20/20/10/10%
.org 0x02247734
    cmp r0, #40
.org 0x0224773E
    cmp r0, #60
.org 0x02247746
    cmp r0, #60
.org 0x0224774A
    cmp r0, #80
.org 0x02247752
    cmp r0, #80
.org 0x02247756
    cmp r0, #90

// Fishing: 40/20/20/10/10%
.org 0x02247778
    cmp r0, #40
.org 0x02247780
    cmp r0, #60
.org 0x02247788
    cmp r0, #80
.org 0x02247790
    cmp r0, #90

// Rock Smash: 70/30%
.org 0x022477B0
    cmp r0, #70

// Headbutt: 20/20/20/20/10/10%
.org 0x022477D4
    cmp r0, #20
.org 0x022477DC
    cmp r0, #40
.org 0x022477E4
    cmp r0, #60
.org 0x022477EC
    cmp r0, #80
.org 0x022477F4
    cmp r0, #90

.close
