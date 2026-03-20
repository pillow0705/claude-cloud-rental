"""
查询腾讯云实例实时价格
用法: python query_price.py [--gpu] [--cpu] [--region ap-chengdu]
"""
import os
import argparse
from tencentcloud.common import credential
from tencentcloud.cvm.v20170312 import cvm_client, models

def query_price(show_gpu=True, show_cpu=True, regions=None):
    cred = credential.Credential(
        os.environ["TENCENT_SECRET_ID"],
        os.environ["TENCENT_SECRET_KEY"]
    )
    if regions is None:
        regions = ["ap-chengdu", "ap-shanghai"]

    zone_map = {
        "ap-guangzhou": "ap-guangzhou-4",
        "ap-shanghai":  "ap-shanghai-5",
        "ap-beijing":   "ap-beijing-5",
        "ap-chengdu":   "ap-chengdu-1",
    }

    gpu_families = {"GN7", "GN10X", "GN10Xp", "GN8", "GN6"}
    cpu_families = {"S5", "S6", "SA2", "SA3"}

    results = []
    for region in regions:
        client = cvm_client.CvmClient(cred, region)
        resp = client.DescribeInstanceTypeConfigs(
            models.DescribeInstanceTypeConfigsRequest()
        )
        for t in resp.InstanceTypeConfigSet:
            is_gpu = t.InstanceFamily in gpu_families and t.GPU and t.GPU > 0
            is_cpu = t.InstanceFamily in cpu_families

            if (is_gpu and not show_gpu) or (is_cpu and not show_cpu):
                continue
            if not is_gpu and not is_cpu:
                continue

            pr_req = models.InquiryPriceRunInstancesRequest()
            pr_req.InstanceChargeType = "POSTPAID_BY_HOUR"
            pr_req.Placement = {"Zone": zone_map.get(region, region + "-1")}
            pr_req.InstanceType = t.InstanceType
            pr_req.ImageId = "img-eb30mz89"
            pr_req.SystemDisk = {"DiskType": "CLOUD_SSD", "DiskSize": 50}
            pr_req.InstanceCount = 1
            try:
                pr = client.InquiryPriceRunInstances(pr_req)
                ip = pr.Price.InstancePrice
                price = ip.UnitPriceDiscount or ip.UnitPrice
                results.append((price, t.InstanceType, region,
                                 t.GPU or 0, t.Memory, t.CPU, is_gpu))
            except Exception:
                pass

    results.sort()
    print("{:<22} {:<14} {:>5} {:>7} {:>5} {:>7}  {}".format(
        "机型", "区域", "GPU", "GPU显存", "CPU", "内存", "按量(元/时)"))
    print("-" * 78)
    seen = set()
    for price, itype, region, gpu, mem, cpu, is_gpu in results:
        if (itype, region) in seen:
            continue
        seen.add((itype, region))
        gpu_str = f"{gpu}×" if is_gpu else "-"
        vram_str = f"{gpu*16}G" if is_gpu else "-"
        print("{:<22} {:<14} {:>5} {:>7} {:>4}C {:>6}G  ¥{:.2f}".format(
            itype, region, gpu_str, vram_str, cpu, mem, price))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--gpu", action="store_true", help="只查GPU实例")
    parser.add_argument("--cpu", action="store_true", help="只查CPU实例")
    parser.add_argument("--region", nargs="+", default=None)
    args = parser.parse_args()

    show_gpu = True if not args.cpu else False
    show_cpu = True if not args.gpu else False
    query_price(show_gpu=show_gpu, show_cpu=show_cpu, regions=args.region)
