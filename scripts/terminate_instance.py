"""
销毁实例（立即停止计费）
用法:
  销毁指定实例: python terminate_instance.py --id ins-xxxxxxxx
  销毁所有实例: python terminate_instance.py --all
"""
import os
import argparse
from tencentcloud.common import credential
from tencentcloud.cvm.v20170312 import cvm_client, models

def terminate(instance_ids, region):
    cred = credential.Credential(
        os.environ["TENCENT_SECRET_ID"],
        os.environ["TENCENT_SECRET_KEY"]
    )
    client = cvm_client.CvmClient(cred, region)
    req = models.TerminateInstancesRequest()
    req.InstanceIds = instance_ids
    client.TerminateInstances(req)
    for iid in instance_ids:
        print(f"已销毁: {iid}，停止计费")


def terminate_all(region):
    cred = credential.Credential(
        os.environ["TENCENT_SECRET_ID"],
        os.environ["TENCENT_SECRET_KEY"]
    )
    client = cvm_client.CvmClient(cred, region)
    resp = client.DescribeInstances(models.DescribeInstancesRequest())
    if resp.TotalCount == 0:
        print("当前无实例")
        return
    ids = [ins.InstanceId for ins in resp.InstanceSet]
    confirm = input(f"确认销毁全部 {len(ids)} 个实例？[y/N] ")
    if confirm.lower() == "y":
        terminate(ids, region)
    else:
        print("已取消")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--id",     nargs="+", help="实例ID（可多个）")
    parser.add_argument("--all",    action="store_true", help="销毁全部实例")
    parser.add_argument("--region", default="ap-chengdu")
    args = parser.parse_args()

    if args.all:
        terminate_all(args.region)
    elif args.id:
        terminate(args.id, args.region)
    else:
        print("请指定 --id ins-xxx 或 --all")
