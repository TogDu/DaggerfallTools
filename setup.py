from dagger import Mesh, BSA, Consts
import argparse


if __name__ == '__main__':
    parser = argparse.ArgumentParser('Daggerfall dungeon editor setup v%d.%d'%(Consts.VER_MAJOR, Consts.VER_MINOR))
    parser.add_argument('-m', help = 'dump models', action='store_true')
    parser.add_argument('-b', help = 'dump blocks (dungeons as JSON, RDI&RMB: TODO)', action='store_true')

    args = parser.parse_args()

    bDone = False
    if args.m: 
        with open('media/bsa/ARCH3D.BSA', 'rb') as f:
            blocks = BSA.BSA()
            blocks.Parse(f)
            for d in blocks.descrs:
                f = open('media/models/%d.3d'%d.id, 'wb')
                f.write(d.record)
                f.close()
            bDone = True
    if args.b:
        with open('media/bsa/BLOCKS.BSA', 'rb') as f:
            blocks = BSA.BSA()
            blocks.Parse(f)
            bDone = True

    if not bDone:
       parser.print_help()
		
