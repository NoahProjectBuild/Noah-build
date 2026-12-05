#include "drivers/nvs_storage_esp32.h"
#include <Preferences.h>

namespace noah::drivers {

namespace {
constexpr char kNamespace[] = "noah_act";
constexpr char kKeyBlob[] = "cal_v1";
}  // namespace

bool NoahCalibrationStore::load(StoredCalibration& out_cfg) {
    Preferences prefs;
    if (!prefs.begin(kNamespace, true)) {
        return false;
    }
    const size_t len = prefs.getBytesLength(kKeyBlob);
    if (len != sizeof(StoredCalibration)) {
        prefs.end();
        return false;
    }
    StoredCalibration tmp{};
    const size_t read_len = prefs.getBytes(kKeyBlob, &tmp, sizeof(tmp));
    prefs.end();
    if (read_len != sizeof(tmp) || tmp.magic != 0x4E4F4148u || tmp.version != 1) {
        return false;
    }
    out_cfg = tmp;
    return true;
}

bool NoahCalibrationStore::save(const StoredCalibration& cfg) {
    Preferences prefs;
    if (!prefs.begin(kNamespace, false)) {
        return false;
    }
    const size_t written = prefs.putBytes(kKeyBlob, &cfg, sizeof(cfg));
    prefs.end();
    return written == sizeof(cfg);
}

bool NoahCalibrationStore::clear() {
    Preferences prefs;
    if (!prefs.begin(kNamespace, false)) {
        return false;
    }
    const bool ok = prefs.clear();
    prefs.end();
    return ok;
}

}  // namespace noah::drivers
