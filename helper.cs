
using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;

namespace A50Audio
{
    public enum ERole { eConsole = 0, eMultimedia = 1, eCommunications = 2 }

    [ComImport, Guid("f8679f50-850a-41cf-9c72-430f290290c8"),
     InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IPolicyConfig
    {
        [PreserveSig] int GetMixFormat([MarshalAs(UnmanagedType.LPWStr)] string pszDeviceName, IntPtr ppFormat);
        [PreserveSig] int GetDeviceFormat([MarshalAs(UnmanagedType.LPWStr)] string pszDeviceName, int bDefault, IntPtr ppFormat);
        [PreserveSig] int ResetDeviceFormat([MarshalAs(UnmanagedType.LPWStr)] string pszDeviceName);
        [PreserveSig] int SetDeviceFormat([MarshalAs(UnmanagedType.LPWStr)] string pszDeviceName, IntPtr pEndpointFormat, IntPtr pMixFormat);
        [PreserveSig] int GetProcessingPeriod([MarshalAs(UnmanagedType.LPWStr)] string pszDeviceName, int bDefault, IntPtr pDefaultPeriod, IntPtr pMinimumPeriod);
        [PreserveSig] int SetProcessingPeriod([MarshalAs(UnmanagedType.LPWStr)] string pszDeviceName, IntPtr pPeriod);
        [PreserveSig] int GetShareMode([MarshalAs(UnmanagedType.LPWStr)] string pszDeviceName, IntPtr pMode);
        [PreserveSig] int SetShareMode([MarshalAs(UnmanagedType.LPWStr)] string pszDeviceName, IntPtr pMode);
        [PreserveSig] int GetPropertyValue([MarshalAs(UnmanagedType.LPWStr)] string pszDeviceName, int bFxStore, IntPtr pKey, IntPtr pValue);
        [PreserveSig] int SetPropertyValue([MarshalAs(UnmanagedType.LPWStr)] string pszDeviceName, int bFxStore, IntPtr pKey, IntPtr pValue);
        [PreserveSig] int SetDefaultEndpoint([MarshalAs(UnmanagedType.LPWStr)] string pszDeviceName, ERole role);
        [PreserveSig] int SetEndpointVisibility([MarshalAs(UnmanagedType.LPWStr)] string pszDeviceName, int bVisible);
    }

    [ComImport, Guid("870AF99C-171D-4F9E-AF0D-E63DF40C2BC9")]
    public class PolicyConfigClient { }

    [ComImport, Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")]
    public class MMDeviceEnumerator { }

    [Guid("A95664D2-9614-4F35-A746-DE8DB63617E6"),
     InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IMMDeviceEnumerator
    {
        [PreserveSig] int EnumAudioEndpoints(int dataFlow, int stateMask, out IntPtr ppDevices);
        [PreserveSig] int GetDefaultAudioEndpoint(int dataFlow, int role, out IMMDevice ppEndpoint);
        [PreserveSig] int GetDevice([MarshalAs(UnmanagedType.LPWStr)] string pwstrId, out IMMDevice ppDevice);
        [PreserveSig] int RegisterEndpointNotificationCallback(IntPtr client);
        [PreserveSig] int UnregisterEndpointNotificationCallback(IntPtr client);
    }

    [Guid("D666063F-1587-4E43-81F1-B948E807363F"),
     InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IMMDevice
    {
        [PreserveSig] int Activate(ref Guid iid, int clsCtx, IntPtr activationParams, [MarshalAs(UnmanagedType.IUnknown)] out object ppInterface);
        [PreserveSig] int OpenPropertyStore(int stgmRead, out IntPtr ppProperties);
        [PreserveSig] int GetId([MarshalAs(UnmanagedType.LPWStr)] out string ppstrId);
        [PreserveSig] int GetState(out int pdwState);
    }

    [Guid("0BD7A1BE-7A1A-44DB-8397-CC5392387B5E"),
     InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IMMDeviceCollection
    {
        [PreserveSig] int GetCount(out uint pcDevices);
        [PreserveSig] int Item(uint nDevice, out IMMDevice ppDevice);
    }

    [StructLayout(LayoutKind.Sequential)]
    public struct PROPERTYKEY
    {
        public Guid fmtid;
        public uint pid;
    }

    [StructLayout(LayoutKind.Sequential)]
    public struct PROPVARIANT
    {
        public ushort vt;
        public ushort wReserved1;
        public ushort wReserved2;
        public ushort wReserved3;
        public IntPtr p;
    }

    [Guid("886D8EEB-8CF2-4446-8D02-CDBA1DBDCF99"),
     InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IPropertyStore
    {
        [PreserveSig] int GetCount(out uint cProps);
        [PreserveSig] int GetAt(uint iProp, out PROPERTYKEY pkey);
        [PreserveSig] int GetValue(ref PROPERTYKEY key, out PROPVARIANT pv);
        [PreserveSig] int SetValue(ref PROPERTYKEY key, ref PROPVARIANT pv);
        [PreserveSig] int Commit();
    }

    [StructLayout(LayoutKind.Sequential)]
    public struct KSPROPERTY
    {
        public Guid Set;
        public uint Id;
        public uint Flags;
    }

    [Guid("2A07407E-6497-4A18-9787-32F79BD0D98F"),
     InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IDeviceTopology
    {
        [PreserveSig] int GetConnectorCount(out uint count);
        [PreserveSig] int GetConnector(uint index, out IConnector connector);
        [PreserveSig] int GetSubunitCount(out uint count);
        [PreserveSig] int GetSubunit(uint index, out IntPtr subunit);
        [PreserveSig] int GetPartById(uint localId, out IntPtr part);
        [PreserveSig] int GetDeviceId([MarshalAs(UnmanagedType.LPWStr)] out string deviceId);
        [PreserveSig] int GetSignalPath(out IntPtr parts);
    }

    [Guid("9C2C4058-23F5-41DE-877A-DF3AF236A09E"),
     InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IConnector
    {
        [PreserveSig] int GetType(out int type);
        [PreserveSig] int GetDataFlow(out int flow);
        [PreserveSig] int ConnectTo(IConnector other);
        [PreserveSig] int Disconnect();
        [PreserveSig] int IsConnected([MarshalAs(UnmanagedType.Bool)] out bool connected);
        [PreserveSig] int GetConnectedTo(out IConnector other);
        [PreserveSig] int GetConnectorIdConnectedTo([MarshalAs(UnmanagedType.LPWStr)] out string id, out IntPtr context);
        [PreserveSig] int GetDeviceIdConnectedTo([MarshalAs(UnmanagedType.LPWStr)] out string id);
    }

    [Guid("AE2DE0E4-5BCA-4F2D-AA46-5D13F8FDB3A9"),
     InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IPart
    {
        [PreserveSig] int GetName([MarshalAs(UnmanagedType.LPWStr)] out string name);
        [PreserveSig] int GetLocalId(out uint id);
        [PreserveSig] int GetGlobalId([MarshalAs(UnmanagedType.LPWStr)] out string id);
        [PreserveSig] int GetPartType(out int type);
        [PreserveSig] int GetSubType(out Guid subtype);
        [PreserveSig] int GetControlInterfaceCount(out uint count);
        [PreserveSig] int GetControlInterface(uint index, out IntPtr controlInterface);
        [PreserveSig] int EnumPartsIncoming(out IntPtr parts);
        [PreserveSig] int EnumPartsOutgoing(out IntPtr parts);
        [PreserveSig] int GetTopologyObject(out IDeviceTopology topology);
    }

    [Guid("28F54685-06FD-11D2-B27A-00A0C9223196"),
     InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    public interface IKsControl
    {
        [PreserveSig] int KsProperty(ref KSPROPERTY property, uint propertyLength,
            IntPtr data, uint dataLength, out uint bytesReturned);
        [PreserveSig] int KsMethod(IntPtr method, uint methodLength,
            IntPtr data, uint dataLength, out uint bytesReturned);
        [PreserveSig] int KsEvent(IntPtr eventData, uint eventLength,
            IntPtr data, uint dataLength, out uint bytesReturned);
    }

    public class Program
    {
        const int eRender = 0;
        const int DEVICE_STATE_ACTIVE = 0x1;
        const int DEVICE_STATE_UNPLUGGED = 0x8;
        const int STGM_READ = 0;
        const int CLSCTX_ALL = 23;
        const uint KSPROPERTY_TYPE_GET = 0x00000001;
        static readonly Guid KSPROPSETID_BtAudio = new Guid("7FA06C40-B8F6-4C7E-8556-E8C33A12E54D");

        static IMMDeviceEnumerator CreateEnumerator()
        {
            return (IMMDeviceEnumerator)new MMDeviceEnumerator();
        }

        static string GetName(IMMDevice dev)
        {
            IntPtr storePtr;
            int hr = dev.OpenPropertyStore(STGM_READ, out storePtr);
            if (hr != 0) return "";
            IPropertyStore store = (IPropertyStore)Marshal.GetObjectForIUnknown(storePtr);
            Marshal.Release(storePtr);
            PROPERTYKEY key = new PROPERTYKEY();
            key.fmtid = new Guid("a45c254e-df1c-4efd-8020-67d146a850e0");
            key.pid = 14;
            PROPVARIANT pv;
            hr = store.GetValue(ref key, out pv);
            if (hr != 0 || (pv.vt != 31 && pv.vt != 30)) return "";
            string name = Marshal.PtrToStringUni(pv.p) ?? "";
            if (pv.p != IntPtr.Zero) Marshal.FreeCoTaskMem(pv.p);
            Marshal.ReleaseComObject(store);
            return name;
        }

        static string GetDefaultId(int role)
        {
            IMMDeviceEnumerator en = CreateEnumerator();
            IMMDevice dev;
            int hr = en.GetDefaultAudioEndpoint(eRender, role, out dev);
            if (hr != 0) return "";
            string id;
            dev.GetId(out id);
            Marshal.ReleaseComObject(dev);
            Marshal.ReleaseComObject(en);
            return id;
        }

        static int List()
        {
            IMMDeviceEnumerator en = CreateEnumerator();
            IntPtr colPtr;
            int hr = en.EnumAudioEndpoints(eRender, DEVICE_STATE_ACTIVE, out colPtr);
            if (hr != 0) { Console.Error.WriteLine("EnumAudioEndpoints failed 0x" + hr.ToString("X")); return 1; }
            IMMDeviceCollection col = (IMMDeviceCollection)Marshal.GetObjectForIUnknown(colPtr);
            Marshal.Release(colPtr);
            uint count;
            col.GetCount(out count);
            string defaultId = GetDefaultId((int)ERole.eMultimedia);
            for (uint i = 0; i < count; i++)
            {
                IMMDevice dev;
                col.Item(i, out dev);
                string id;
                dev.GetId(out id);
                string name = GetName(dev);
                string def = (id == defaultId) ? "1" : "0";
                Console.WriteLine(def + "\t" + id + "\t" + name);
                Marshal.ReleaseComObject(dev);
            }
            Marshal.ReleaseComObject(col);
            Marshal.ReleaseComObject(en);
            return 0;
        }

        static int SetDefault(string id)
        {
            IPolicyConfig pc = (IPolicyConfig)new PolicyConfigClient();
            int worst = 0;
            foreach (ERole role in new ERole[] { ERole.eConsole, ERole.eMultimedia, ERole.eCommunications })
            {
                int hr = pc.SetDefaultEndpoint(id, role);
                if (hr != 0) worst = hr;
            }
            Marshal.ReleaseComObject(pc);
            if (worst != 0) { Console.Error.WriteLine("SetDefaultEndpoint failed 0x" + worst.ToString("X")); return 1; }
            Console.WriteLine("OK");
            return 0;
        }

        static void Release(object value)
        {
            if (value != null && Marshal.IsComObject(value)) Marshal.ReleaseComObject(value);
        }

        static IKsControl GetKsControl(IMMDevice endpoint)
        {
            Guid topologyIid = typeof(IDeviceTopology).GUID;
            object topologyObject;
            if (endpoint.Activate(ref topologyIid, CLSCTX_ALL, IntPtr.Zero, out topologyObject) < 0)
                return null;
            IDeviceTopology topology = (IDeviceTopology)topologyObject;
            try
            {
                uint count;
                if (topology.GetConnectorCount(out count) < 0) return null;
                for (uint i = 0; i < count; i++)
                {
                    IConnector connector = null;
                    IConnector other = null;
                    IDeviceTopology otherTopology = null;
                    IMMDeviceEnumerator en = null;
                    IMMDevice device = null;
                    try
                    {
                        if (topology.GetConnector(i, out connector) < 0 || connector == null) continue;
                        bool connected;
                        if (connector.IsConnected(out connected) < 0 || !connected) continue;
                        if (connector.GetConnectedTo(out other) < 0 || other == null) continue;
                        IPart part = other as IPart;
                        if (part == null || part.GetTopologyObject(out otherTopology) < 0 || otherTopology == null)
                            continue;
                        string deviceId;
                        if (otherTopology.GetDeviceId(out deviceId) < 0 || String.IsNullOrEmpty(deviceId))
                            continue;
                        en = CreateEnumerator();
                        if (en.GetDevice(deviceId, out device) < 0 || device == null) continue;
                        Guid ksIid = typeof(IKsControl).GUID;
                        object ksObject;
                        if (device.Activate(ref ksIid, CLSCTX_ALL, IntPtr.Zero, out ksObject) >= 0 && ksObject != null)
                            return (IKsControl)ksObject;
                    }
                    finally
                    {
                        Release(device);
                        Release(en);
                        Release(otherTopology);
                        Release(other);
                        Release(connector);
                    }
                }
                return null;
            }
            finally { Release(topology); }
        }

        static int ReconnectEndpoint(string id)
        {
            IMMDeviceEnumerator en = CreateEnumerator();
            try
            {
                IMMDevice endpoint;
                int hr = en.GetDevice(id, out endpoint);
                if (hr < 0 || endpoint == null) return hr;
                try
                {
                    IKsControl ks = GetKsControl(endpoint);
                    if (ks == null)
                    {
                        Console.Error.WriteLine("Bluetooth audio reconnect is unavailable for this endpoint");
                        return unchecked((int)0x80004002);
                    }
                    try
                    {
                        KSPROPERTY property = new KSPROPERTY();
                        property.Set = KSPROPSETID_BtAudio;
                        property.Id = 0;
                        property.Flags = KSPROPERTY_TYPE_GET;
                        uint bytesReturned;
                        return ks.KsProperty(ref property, (uint)Marshal.SizeOf(typeof(KSPROPERTY)),
                            IntPtr.Zero, 0, out bytesReturned);
                    }
                    finally { Release(ks); }
                }
                finally { Release(endpoint); }
            }
            finally { Release(en); }
        }

        static int ConnectByName(string name)
        {
            IMMDeviceEnumerator en = CreateEnumerator();
            try
            {
                IntPtr colPtr;
                int hr = en.EnumAudioEndpoints(eRender,
                    DEVICE_STATE_ACTIVE | DEVICE_STATE_UNPLUGGED, out colPtr);
                if (hr != 0)
                {
                    Console.Error.WriteLine("EnumAudioEndpoints failed 0x" + hr.ToString("X"));
                    return 1;
                }
                IMMDeviceCollection col = (IMMDeviceCollection)Marshal.GetObjectForIUnknown(colPtr);
                Marshal.Release(colPtr);
                try
                {
                    uint count;
                    col.GetCount(out count);
                    for (uint i = 0; i < count; i++)
                    {
                        IMMDevice endpoint = null;
                        try
                        {
                            if (col.Item(i, out endpoint) < 0 || endpoint == null) continue;
                            if (!String.Equals(GetName(endpoint), name, StringComparison.OrdinalIgnoreCase)) continue;
                            int state;
                            endpoint.GetState(out state);
                            if ((state & DEVICE_STATE_ACTIVE) != 0)
                            {
                                Console.WriteLine("ALREADY_CONNECTED");
                                return 0;
                            }
                            string id;
                            endpoint.GetId(out id);
                            hr = ReconnectEndpoint(id);
                            if (hr < 0)
                            {
                                Console.Error.WriteLine("Bluetooth reconnect failed 0x" + hr.ToString("X"));
                                return 1;
                            }
                            Console.WriteLine("OK");
                            return 0;
                        }
                        finally { Release(endpoint); }
                    }
                }
                finally { Release(col); }
                Console.Error.WriteLine("Audio endpoint not found: " + name);
                return 1;
            }
            finally { Release(en); }
        }

        public static int Main(string[] args)
        {
            if (args.Length == 1 && args[0] == "list") return List();
            if (args.Length == 2 && args[0] == "set") return SetDefault(args[1]);
            if (args.Length == 2 && args[0] == "connect") return ConnectByName(args[1]);
            if (args.Length == 1 && args[0] == "getdefault") { Console.WriteLine(GetDefaultId((int)ERole.eMultimedia)); return 0; }
            Console.Error.WriteLine("usage: list | set <id> | connect <name> | getdefault");
            return 2;
        }
    }
}
