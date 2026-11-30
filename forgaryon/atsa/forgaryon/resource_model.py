"""Tagged resource polymorphism; ontology never changes the costing formula."""
from dataclasses import dataclass
from typing import ClassVar

@dataclass(frozen=True)
class ResourceDescriptor:
    id:str
    kind:str
    subtype:str
    unit:str
    modality:ClassVar[str]

    def export(self):
        return {'id':self.id,'kind':self.kind,'modality':self.modality,
                'subtype':self.subtype,'unit':self.unit,'model_class':type(self).__name__}

@dataclass(frozen=True)
class PhysicalResource(ResourceDescriptor):
    modality:ClassVar[str]='physical'

@dataclass(frozen=True)
class HumanTimeResource(ResourceDescriptor):
    modality:ClassVar[str]='human'

@dataclass(frozen=True)
class DigitalResource(ResourceDescriptor):
    modality:ClassVar[str]='digital'

def resource_descriptor(data):
    cls={'physical':PhysicalResource,'human':HumanTimeResource,'digital':DigitalResource}[data['modality']]
    return cls(data['id'],data['kind'],data['subtype'],data['unit'])
