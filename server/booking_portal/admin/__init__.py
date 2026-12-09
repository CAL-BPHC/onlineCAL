from django.contrib import admin

from booking_portal.admin.balance_top_up_log import BalanceTopUpLogAdmin
from booking_portal.admin.pricing_rules import (
    AdditionalPricingRulesAdmin,
    ModePricingRulesAdmin,
)
from booking_portal.models.user import BalanceTopUpLog

from ..models import (
    Announcement,
    CustomUser,
    Department,
    EmailModel,
    Faculty,
    FacultyRequest,
    Instrument,
    InstrumentEmail,
    LabAssistant,
    Slot,
    Student,
    StudentRequest,
)
from ..models.instrument.instrument import AdditionalPricingRules, ModePricingRules
from ..models.instrument.requests import *
from .announcement import AnnouncementAdmin
from .email import EmailAdmin
from .instrument import InstrumentAdmin
from .instrument_email import InstrumentEmailAdmin
from .request import FacultyRequestAdmin, RequestAdmin
from .slot import SlotAdmin
from .user import (
    CustomUserAdmin,
    DepartmentAdmin,
    FacultyAdmin,
    LabAssistantAdmin,
    StudentAdmin,
)

admin.site.register(Student, StudentAdmin)
admin.site.register(Faculty, FacultyAdmin)
admin.site.register(EmailModel, EmailAdmin)
admin.site.register(LabAssistant, LabAssistantAdmin)
admin.site.register(Instrument, InstrumentAdmin)
admin.site.register(StudentRequest, RequestAdmin)
admin.site.register(FacultyRequest, FacultyRequestAdmin)
admin.site.register(Slot, SlotAdmin)
admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Department, DepartmentAdmin)
admin.site.register(AdditionalPricingRules, AdditionalPricingRulesAdmin)
admin.site.register(ModePricingRules, ModePricingRulesAdmin)
admin.site.register(UserDetail)
admin.site.register(FTIR)
admin.site.register(FESEM)
admin.site.register(LCMS)
admin.site.register(TCSPC)
admin.site.register(Rheometer)
admin.site.register(AAS)
admin.site.register(TGA)
admin.site.register(BET)
admin.site.register(CDSpectrophotometer)
admin.site.register(LSCM)
admin.site.register(DSC)
admin.site.register(GC)
admin.site.register(EDXRF)
admin.site.register(HPLC)
admin.site.register(HPLC_FD)
admin.site.register(NMR)
admin.site.register(PXRD)
admin.site.register(SAXS_WAXS)
admin.site.register(SCXRD)
admin.site.register(XPS)
admin.site.register(UVSpectrophotometer)
admin.site.register(UTM)
admin.site.register(VSM)
admin.site.register(EPR_ESR)
admin.site.register(GPC)
admin.site.register(CHNS)
admin.site.register(RT_PCR)
admin.site.register(Quantachrome)
admin.site.register(DLS)
admin.site.register(BDFACS)
admin.site.register(ContactAngle)
admin.site.register(DigitalPolarimeter)
admin.site.register(Fluorolog3)
admin.site.register(Fluoromax)
admin.site.register(SpectraFluorimeter)
admin.site.register(Ultracentrifuge)
admin.site.register(FreezeDryer)
admin.site.register(TubularMuffleFurnace)
admin.site.register(AFM)
admin.site.register(ICPMS)
admin.site.register(ConfocalRamanSpectrometer)
admin.site.register(DSCTGA)
admin.site.register(FluorescenceMicroscope)
admin.site.register(NanoDrop)
admin.site.register(DLSZetasizer)
admin.site.register(TGASetline)
admin.site.register(SpectraMax)
admin.site.register(GCMS)
admin.site.register(HighPressureFlowReactor)
admin.site.register(HighPressureBatchReactor)
admin.site.register(HighPressureGasAdsorption)
admin.site.register(BatteryFabricationTesting)
admin.site.register(SolarSimulator)
admin.site.register(KeithleySourceMeter)
admin.site.register(InSituFTIR)
admin.site.register(Glovebox)
admin.site.register(ImpedanceAnalyzer)
admin.site.register(Announcement, AnnouncementAdmin)
admin.site.register(InstrumentEmail, InstrumentEmailAdmin)
admin.site.register(BalanceTopUpLog, BalanceTopUpLogAdmin)
