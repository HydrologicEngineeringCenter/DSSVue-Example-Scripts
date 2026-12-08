import os
from hec.heclib.dss import HecDss
from hec.heclib.util import Heclib
from hec.dssgui import Dss6Converter


def convert_to_dss_version_7(filename):
  """
  Converts filename to a version 7 DSS file if necessary.

  Must run inside DSSVue. Dss6Converter.convert() spawns a separate JVM
  using the legacy heclib (hec-monolith 6.4.1) in <DSSVue>/legacy, which
  can does the conversion. 
  """
  if Heclib.zgetFileVersion(filename) == 7:
    print("already a version 7 file: " + filename)
    return True

  base_name, extension = os.path.splitext(filename)
  backup_name = base_name + "_backup" + extension
  if os.path.exists(backup_name):
    os.remove(backup_name)
  os.rename(filename, backup_name)

  if Dss6Converter.convert(backup_name, filename):
    print("converted, v6 backup kept at: " + backup_name)
    return True

  if os.path.exists(filename):
    os.remove(filename)  # remove partial output
  os.rename(backup_name, filename)
  print("conversion failed, original restored")
  return False


filename = r"c:\tmp\sample.dss"
convert_to_dss_version_7(filename)

dss = HecDss.open(filename)
print(str(dss.getCondensedCatalog().size()) + " records in " + filename)
dss.close()
