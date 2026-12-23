from dagger import Consts
import struct
import numpy 

def GetPath(findex, type):
    return Consts.TEXTURE_LIB_PATH + 'TEXTURE.%03d/%d-0.PNG'%(findex, type)

def GetTextureSize(findex, type):
    x, y = 0, 0
    path = GetPath(findex, type)
    with open(path, 'rb') as img:
        img.seek(0x10)
        x, y = struct.unpack('>ii', img.read(8))

    return x, y



def planarPointsProjection(points, P1, P2, P3, uv1, uv2, uv3):
    plane_vec1 = numpy.array(P2) - numpy.array(P1)
    plane_vec2 = numpy.array(P3) - numpy.array(P1)

    plane_matrix = numpy.column_stack((plane_vec1, plane_vec2))

    points_vec = numpy.array(points) - numpy.array(P1)

    #get x as  B @ x = D
    alpha, beta = numpy.linalg.lstsq(plane_matrix, points_vec.T, rcond=None)[0]

    uv1 = numpy.array(uv1)
    uv2 = numpy.array(uv2)
    uv3 = numpy.array(uv3)

    u = uv1[0] + alpha*(uv2[0]-uv1[0]) + beta*(uv3[0]-uv1[0])
    v = uv1[1] + alpha*(uv2[1]-uv1[1]) + beta*(uv3[1]-uv1[1])

    return numpy.column_stack((u, v))