/* rr_license.h - Offline one-device license state and activation. */
#ifndef RR_LICENSE_H
#define RR_LICENSE_H

#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

#define RR_LICENSE_CODE_LEN 19 /* XXXX-XXXX-XXXX-XXXX */

enum {
    RR_LIC_STATUS_MISSING = 0,
    RR_LIC_STATUS_ACTIVE = 1,
    RR_LIC_STATUS_INVALID = 2,
    RR_LIC_STATUS_WRONG_PC = 3,
    RR_LIC_STATUS_DEBUGGER = 4,
    RR_LIC_STATUS_IO = 5
};

typedef struct RR_LICENSE_INFO {
    int valid;
    int status;
    char machine[RR_LICENSE_CODE_LEN + 1];
    char plan[16];
    char holder[40];
} RR_LICENSE_INFO;

/* Stable Machine ID for this PC (computed on first use). */
const char* rr_license_machine_code(void);

/* Refresh license state from disk + anti-debug checks. Returns the status. */
int rr_license_init(void);

/* Fast, repeatedly refreshed gate. 1 only while a valid license for this PC
 * is loaded and no debugger is present. */
int rr_license_valid(void);

/* Verify and store a license token in %APPDATA%\RobRun\license.key.
 * Returns one of the RR_LIC_STATUS_* codes. */
int rr_license_activate(const char* token);

/* Snapshot for UI/CLI. Triggers a refresh when due. */
void rr_license_info(RR_LICENSE_INFO* out);

const char* rr_license_status_key(int status);
const char* rr_license_status_message(int status);

#ifdef __cplusplus
}
#endif
#endif
