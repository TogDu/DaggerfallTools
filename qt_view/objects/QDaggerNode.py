from PyQt5.Qt3DCore import *

from qt_view.objects.nodes import QDaggerLight, QDaggerBillboard, QDaggerMesh, QDaggerWireMesh
from dagger import Consts

class QDaggerNode():
    def __init__(self, rdb, obj, asType=None):
        self.obj = obj
        self.rdb = rdb
        match asType if asType else obj["type"]:
            case Consts.MODEL_TYPE:
                self.handler = QDaggerMesh.QDaggerMesh(obj)
            case Consts.LIGHT_TYPE:
                self.handler = QDaggerLight.QDaggerLight(obj)
            case Consts.BILLBOARD_TYPE:
                self.handler = QDaggerBillboard.QDaggerBillboard(obj)
            case Consts.DBG_WIRE_TYPE:
                self.handler = QDaggerWireMesh.QDaggerWireMesh(obj)
            case _:
                print('un handled type %d'%obj["type"])
                self.handler = None

    def addToScene(self, scene):
        if self.handler:
            self.handler.toNodes(self.rdb, scene)
        return self.handler