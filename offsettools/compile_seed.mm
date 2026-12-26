// OffsetFinder2 - compile_seed.mm
// Constantin Clerc (c22dev) - 0.1.0
//
// compile a model.mil for a target ANE generation with Apple's ANECompiler
// (based on coreml_to_ane_hwx mil_to_hwx, BSD-3-Clause, Koan-Sin Tan)
//
// usage: compile_seed <arch> <input dir> <output dir> [name]
//   the input dir must contain model.mil (h18_zero_seed.mil is a seed)
//   output: <output dir>/<name>_<arch>/model.hwx
//   arch: h13 h14 h15 h16 h17 h18 h18g h19 (h11/h12 reject the ios18 seed)
//
// build: clang++ -std=c++17 -x objective-c++ -framework Foundation -framework CoreFoundation \
//            -F/System/Library/PrivateFrameworks -framework ANECompiler -framework ANEServices \
//            compile_seed.mm -o compile_seed

#import <Foundation/Foundation.h>
#include <cstdio>
#include <string>
#include <sys/stat.h>

extern "C" int ANECCompile(NSDictionary *options, NSDictionary *flags,
                           void (^callback)(unsigned int status, NSDictionary *statusDict));

static std::string slash(const std::string &p)
{
    return p.empty() || p.back() == '/' ? p : p + "/";
}

int main(int argc, char **argv)
{
    @autoreleasepool {
        if (argc < 4) {
            fprintf(stderr, "usage: %s <arch> <input dir> <output dir> [name]\n", argv[0]);
            return 64;
        }
        std::string arch = argv[1];
        std::string in = slash(argv[2]);
        std::string out = slash(argv[3]) + (argc > 4 ? argv[4] : std::string("seed")) + "_" + arch + "/";
        mkdir(slash(argv[3]).c_str(), 0755);
        mkdir(out.c_str(), 0755);

        NSDictionary *net = @{
            @"NetworkSourceFileName": @"model.mil",
            @"NetworkSourcePath": [NSString stringWithUTF8String:in.c_str()],
        };
        NSDictionary *options = @{
            @"InputNetworks": @[net],
            @"OutputFilePath": [NSString stringWithUTF8String:out.c_str()],
            @"OutputFileName": @"model.hwx",
        };
        NSDictionary *flags = @{
            @"TargetArchitecture": [NSString stringWithUTF8String:arch.c_str()],
            @"UseExtendedMachoFormat": @YES,
        };
        __block unsigned int finalStatus = 1;
        int ret = ANECCompile(options, flags, ^(unsigned int status, NSDictionary *dict) {
            finalStatus = status;
            if (status) NSLog(@"compile error (%u): %@", status, dict);
        });
        if (ret || finalStatus) {
            fprintf(stderr, "ANECCompile failed (ret=%d status=%u)\n", ret, finalStatus);
            return 1;
        }
        printf("%smodel.hwx\n", out.c_str());
    }
    return 0;
}
