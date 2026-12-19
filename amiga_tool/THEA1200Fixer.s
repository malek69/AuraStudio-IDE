        machine 68020
        section code,code
start:  move.l  a0,a2
        move.l  d0,d2
        move.l  4.w,a6
        lea     dosn(pc),a1
        moveq   #36,d0
        jsr     -552(a6)        ; OpenLibrary("dos.library",36)
        tst.l   d0
        beq.w   .exit
        move.l  d0,a6
        lea     banner(pc),a0
        move.l  a0,d1
        jsr     -948(a6)        ; PutStr
        ; Sprawdz argument CLI (czy podano nazwe pliku .lha)
        cmp.l   #2,d2
        blt.s   .batch
        lea     cmdbuf(pc),a1
        lea     cmdpre(pc),a0
.cp1:   move.b  (a0)+,(a1)+
        bne.s   .cp1
        subq.l  #1,a1
.cp2:   move.b  (a2)+,d0
        cmp.b   #10,d0
        beq.s   .cp3
        tst.b   d0
        beq.s   .cp3
        move.b  d0,(a1)+
        bra.s   .cp2
.cp3:   clr.b   (a1)
        lea     cmdbuf(pc),a0
        move.l  a0,d1
        moveq   #0,d2
        moveq   #0,d3
        jsr     -222(a6)        ; Execute
        bra.s   .close
.batch: lea     batcmd(pc),a0
        move.l  a0,d1
        moveq   #0,d2
        moveq   #0,d3
        jsr     -222(a6)        ; Execute
.close: move.l  a6,a1
        move.l  4.w,a6
        jsr     -414(a6)        ; CloseLibrary
.exit:  moveq   #0,d0
        rts
dosn:   dc.b    "dos.library",0
banner: dc.b    "THEA1200 LHA Fixer v1.0.5 (AmigaOS/Workbench)",10,"Przetwarzanie archiwow .lha...",10,0
cmdpre: dc.b    "Execute S:THEA1200Fix.script ",0
batcmd: dc.b    "Execute S:THEA1200Fix.script ALL",0
        even
cmdbuf: dcb.b   256,0
